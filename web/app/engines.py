"""转换引擎 —— 桌面版 PDFConverterCore 各 Engine 的 Web 移植。

引擎划分与桌面版一一对应：
- PyMuPDF        ← PDFKitEngine（合并/旋转/水印/图片→PDF）
- Poppler        ← PopplerEngine（PDF→图片 / PDF→文本）
- qpdf           ← QpdfEngine（拆分 / 加密 / 解密）
- Ghostscript    ← GhostscriptEngine（压缩）
- LibreOffice    ← LibreOfficeEngine（Office↔PDF，桌面版的 MS Office/iWork
                   AppleScript 链路在服务端不可用，统一走 LibreOffice）
- Tesseract      ← TesseractEngine（OCR 可搜索 PDF）
- Playwright     ← AppWebKitEngine（HTML→PDF）
- DeepSeek       ← AppLLMEngine（AI 摘要 / 翻译 / Markdown）
"""
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Awaitable, Callable

try:                      # PyMuPDF >= 1.26 推荐新包名
    import pymupdf as fitz
except ImportError:
    import fitz

from . import page_selection
from .catalog import output_suffix
from .config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL
from .tools import ConversionError, ToolMissing, require_tool, run_checked

ProgressFn = Callable[[float], Awaitable[None]]


@dataclass
class JobContext:
    """对应桌面版 ConversionContext：任务目录、输入文件、参数、进度回调。"""
    job_id: str
    type: str
    inputs: list[Path]
    work_dir: Path
    params: dict
    progress: ProgressFn = field(repr=False, default=None)

    async def set_progress(self, value: float):
        if self.progress:
            await self.progress(value)

    def param(self, key: str, default=None):
        return self.params.get(key, default)

    def page_range(self) -> tuple[int, int | None] | None:
        rng = self.params.get("pageRange")
        if not rng or not rng.get("start"):
            return None
        start = max(1, int(rng["start"]))
        end = int(rng["end"]) if rng.get("end") else None
        return (start, end)

    def output(self, stem: str, suffix: str, ext: str) -> Path:
        """对应 makeOutputURL：输出统一放进 job 目录的 out/ 子目录。"""
        out_dir = self.work_dir / "out"
        out_dir.mkdir(parents=True, exist_ok=True)
        return out_dir / f"{stem}{suffix}.{ext}"


def _stem(path: Path) -> str:
    return path.stem


def _need_input(ctx: JobContext, what: str) -> Path:
    if not ctx.inputs:
        raise ConversionError(f"请选择{what}")
    return ctx.inputs[0]


# ────────────────────────── Poppler 引擎 ──────────────────────────

async def _poppler_pdf_to_images(ctx: JobContext) -> list[Path]:
    input = _need_input(ctx, "PDF")
    pdftoppm = require_tool("pdftoppm")
    dpi = str(int(ctx.param("dpi", 150)))
    fmt, ext = {"pdfToPNG": ("png", "png"),
                "pdfToJPEG": ("jpeg", "jpg"),
                "pdfToTIFF": ("tiff", "tiff")}[ctx.type]
    stem = _stem(input)
    prefix = ctx.work_dir / "pages" / stem
    prefix.parent.mkdir(parents=True, exist_ok=True)

    args: list[str] = []
    rng = ctx.page_range()
    if rng:
        args += ["-f", str(rng[0])]
        if rng[1]:
            args += ["-l", str(rng[1])]
    if ctx.type == "pdfToJPEG":
        # 桌面版 v0.5.1：jpegQuality 通过 -jpegopt 生效（0-100）
        quality = max(0, min(100, int(ctx.param("jpegQuality", 85))))
        args += ["-jpegopt", f"quality={quality}"]
    args += [f"-{fmt}", "-r", dpi, str(input), str(prefix)]

    await ctx.set_progress(0.1)
    await run_checked([pdftoppm] + args)
    await ctx.set_progress(0.9)

    files = sorted(prefix.parent.glob(f"{stem}-*.{ext}"), key=lambda p: p.name)
    if not files:
        raise ConversionError("未生成输出文件", details="pdftoppm 退出码为 0 但没有产出图片")
    outs = []
    for f in files:
        dest = ctx.output(stem, "-" + f.stem.split("-")[-1], ext)
        shutil.move(str(f), dest)
        outs.append(dest)
    return outs


async def _poppler_pdf_to_text(ctx: JobContext) -> list[Path]:
    input = _need_input(ctx, "PDF")
    pdftotext = require_tool("pdftotext")
    out = ctx.output(_stem(input), output_suffix(ctx.type), "txt")
    args: list[str] = []
    rng = ctx.page_range()
    if rng:
        # 桌面版 v0.5.1：-f 恒定、-l 仅在有结束页时追加
        args += ["-f", str(rng[0])]
        if rng[1]:
            args += ["-l", str(rng[1])]
    args += [str(input), str(out)]
    await ctx.set_progress(0.3)
    await run_checked([pdftotext] + args)
    await ctx.set_progress(0.9)
    if not out.exists():
        raise ConversionError("未生成输出文件", details=str(out))
    return [out]


# ────────────────────────── qpdf 引擎 ──────────────────────────

async def _qpdf_split(ctx: JobContext) -> list[Path]:
    input = _need_input(ctx, "PDF")
    qpdf = require_tool("qpdf")
    stem = _stem(input)
    out = ctx.output(stem, output_suffix(ctx.type), "pdf")
    await run_checked([qpdf, "--split-pages", str(input), str(out)])
    # 只收集拆分产物，排除命名基底（桌面版 v0.5.1 同款修正）
    outputs = sorted(out.parent.glob(f"{stem}_split-*.pdf"), key=lambda p: p.name)
    if not outputs:
        raise ConversionError("未生成输出文件", details=str(out))
    return outputs


async def _qpdf_encrypt(ctx: JobContext) -> list[Path]:
    return await _qpdf_crypt(ctx, encrypt=True)


async def _qpdf_decrypt(ctx: JobContext) -> list[Path]:
    return await _qpdf_crypt(ctx, encrypt=False)


async def _qpdf_crypt(ctx: JobContext, encrypt: bool) -> list[Path]:
    input = _need_input(ctx, "PDF")
    qpdf = require_tool("qpdf")
    password = ctx.param("password") or ""
    if not password:
        raise ConversionError("请设置密码")
    suffix = output_suffix("encryptPDF" if encrypt else "decryptPDF")
    out = ctx.output(_stem(input), suffix, "pdf")
    if encrypt:
        args = [qpdf, "--encrypt", password, password, "256", "--", str(input), str(out)]
    else:
        args = [qpdf, f"--password={password}", "--decrypt", str(input), str(out)]
    await run_checked(args)
    return [out]


# ────────────────────────── Ghostscript 引擎 ──────────────────────────

async def _gs_compress(ctx: JobContext) -> list[Path]:
    input = _need_input(ctx, "PDF")
    gs = require_tool("gs")
    level = ctx.param("compressionLevel", "ebook")
    out = ctx.output(_stem(input), output_suffix(ctx.type), "pdf")
    args = ["-sDEVICE=pdfwrite", "-dCompatibilityLevel=1.4", f"-dPDFSETTINGS=/{level}",
            "-dNOPAUSE", "-dQUIET", "-dBATCH", f"-sOutputFile={out}", str(input)]
    await run_checked([gs] + args)
    return [out]


# ────────────────────────── PyMuPDF 引擎（PDFKit 替代） ──────────────────────────

async def _fitz_merge(ctx: JobContext) -> list[Path]:
    if len(ctx.inputs) < 2:
        raise ConversionError("合并至少需要 2 个 PDF")
    merged = fitz.open()
    for path in ctx.inputs:
        with fitz.open(path) as doc:
            merged.insert_pdf(doc)
    out = ctx.output(_stem(ctx.inputs[0]), output_suffix(ctx.type), "pdf")
    merged.save(str(out))
    merged.close()
    return [out]


async def _fitz_image_to_pdf(ctx: JobContext) -> list[Path]:
    images = sorted(ctx.inputs, key=lambda p: p.name)
    doc = fitz.open()
    for img in images:
        try:
            pix = fitz.Pixmap(str(img))
            # 像素尺寸按 72dpi 折算成页面点数，与 img2pdf 习惯一致
            page = doc.new_page(width=pix.width, height=pix.height)
            page.insert_image(page.rect, filename=str(img))
            pix = None
        except Exception as e:
            raise ConversionError(f"无法读取图片: {img.name}", details=str(e))
    out = ctx.output(_stem(images[0]), output_suffix(ctx.type), "pdf")
    doc.save(str(out))
    doc.close()
    return [out]


async def _fitz_rotate(ctx: JobContext) -> list[Path]:
    input = _need_input(ctx, "PDF")
    degrees = int(ctx.param("rotationDegrees", 90))
    # 桌面版 v0.5.1：只设置 /Rotate（增量旋转），不交换 mediaBox
    with fitz.open(input) as doc:
        for page in doc:
            page.set_rotation((page.rotation + degrees) % 360)
        out = ctx.output(_stem(input), output_suffix(ctx.type), "pdf")
        doc.save(str(out))
    return [out]


async def _fitz_watermark(ctx: JobContext) -> list[Path]:
    input = _need_input(ctx, "PDF")
    text = ctx.param("watermarkText") or ""
    if not text.strip():
        raise ConversionError("请输入水印文字")
    with fitz.open(input) as doc:
        # 内置 helv 字体不支持 CJK（会写成问号）：含非 ASCII 时用 china-s（宋体）
        fontname = "helv" if text.isascii() else "china-s"
        for page in doc:
            r = page.rect
            box = fitz.Rect(r.width * 0.25, r.height * 0.45, r.width * 0.75, r.height * 0.45 + 40)
            page.insert_textbox(box, text, fontsize=24, fontname=fontname,
                                color=(0.5, 0.5, 0.5), fill_opacity=0.35,
                                align=fitz.TEXT_ALIGN_CENTER)
        out = ctx.output(_stem(input), output_suffix(ctx.type), "pdf")
        doc.save(str(out))
    return [out]


# ────────────────────────── 页面管理引擎（PyMuPDF） ──────────────────────────
#
# 对应桌面版 `PageToolsEngine`：删除页 / 提取页 / 重排页。
# 语义与 Swift 端完全一致，页码语法由 `page_selection.py` 定义。


def _resolve_selection(spec, page_count: int) -> list[int]:
    """解析并校验页码表达式，返回去重后的页码（保持书写顺序）。"""
    pages = page_selection.parse(spec)
    if not pages:
        raise ConversionError("请填写页码，例如 1-3,5")
    out_of_range = [p for p in pages if p > page_count]
    if out_of_range:
        raise ConversionError(f"页码 {out_of_range[0]} 超出文档范围（共 {page_count} 页）")
    return pages


async def _fitz_delete_pages(ctx: JobContext) -> list[Path]:
    """删除指定页，输出剩余页组成的新 PDF。"""
    input = _need_input(ctx, "PDF")
    with fitz.open(input) as doc:
        total = doc.page_count
        pages = set(_resolve_selection(ctx.param("pageSelection"), total))
        keep = [i for i in range(total) if (i + 1) not in pages]
        if not keep:
            raise ConversionError("所有页面都被删除，无法生成结果")
        out = ctx.output(_stem(input), output_suffix(ctx.type), "pdf")
        new = fitz.open()
        for pno in keep:
            new.insert_pdf(doc, from_page=pno, to_page=pno)
        new.save(str(out))
        new.close()
    return [out]


async def _fitz_extract_pages(ctx: JobContext) -> list[Path]:
    """把指定页抽取成一份新的 PDF，原文件保持不变。"""
    input = _need_input(ctx, "PDF")
    with fitz.open(input) as doc:
        pages = _resolve_selection(ctx.param("pageSelection"), doc.page_count)
        out = ctx.output(_stem(input), output_suffix(ctx.type), "pdf")
        new = fitz.open()
        # 按文档顺序插入，保证产物里的页序与原文件一致
        for pno in sorted(pages):
            new.insert_pdf(doc, from_page=pno - 1, to_page=pno - 1)
        new.save(str(out))
        new.close()
    return [out]


async def _fitz_reorder_pages(ctx: JobContext) -> list[Path]:
    """按用户指定的顺序重新排列页面。

    语义与删除 / 提取不同：**顺序本身就是内容**。
    用户写 `"5,1,3"`，产物就是第 5 页 → 第 1 页 → 第 3 页。
    未在表达式中出现的页面会按原相对顺序追加到末尾。
    """
    input = _need_input(ctx, "PDF")
    with fitz.open(input) as doc:
        total = doc.page_count
        ordered = _resolve_selection(ctx.param("pageOrder"), total)
        listed = set(ordered)
        final_order = ordered + [i for i in range(1, total + 1) if i not in listed]
        out = ctx.output(_stem(input), output_suffix(ctx.type), "pdf")
        new = fitz.open()
        for pno in final_order:
            new.insert_pdf(doc, from_page=pno - 1, to_page=pno - 1)
        new.save(str(out))
        new.close()
    return [out]


# ────────────────────────── 涂黑脱敏引擎（PyMuPDF） ──────────────────────────
#
# 「真删除」而不是「画黑框」：
#   画黑框只是视觉遮挡，底层文字仍在文件里，复制粘贴即可还原——
#   拿它做脱敏是危险的。因此这里用 PyMuPDF 的 redaction 流程：
#   标记矩形 → apply_redactions() 重写页面内容流，把文字与图像真正抹掉。
#
# 桌面版暂不提供此功能：PDFKit 的公开 API 没有 redaction 支持
# （已实测确认 PDFPage / PDFDocument 均无相关方法），
# 用「画黑框」冒充涂黑会给出错误的安全承诺。


def _parse_rect_specs(raw: str, page) -> list:
    """解析矩形坐标串，每行一个 `x0,y0,x1,y1`（PDF 点坐标系，左上角为原点）。

    坐标会被裁剪到页面范围内；无法解析的行被静默忽略。
    """
    rects = []
    for line in raw.splitlines():
        parts = [p.strip() for p in line.replace("，", ",").split(",") if p.strip() != ""]
        if len(parts) != 4:
            continue
        try:
            x0, y0, x1, y1 = (float(p) for p in parts)
        except ValueError:
            continue
        rect = fitz.Rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        clipped = rect & page.rect          # 与页面范围求交集
        if clipped.is_empty or clipped.is_infinite:
            continue
        rects.append(clipped)
    return rects


async def _fitz_redact(ctx: JobContext) -> list[Path]:
    """按关键词或坐标涂黑敏感内容，输出真正不可还原的 PDF。"""
    input = _need_input(ctx, "PDF")
    mode = str(ctx.param("redactMode", "text") or "text")
    keywords = [k.strip() for k in str(ctx.param("redactText") or "").split(",") if k.strip()]
    raw_rects = str(ctx.param("redactRects") or "")

    if mode == "text":
        if not keywords:
            raise ConversionError("请填写要脱敏的关键词，多个关键词用英文逗号分隔")
    elif not raw_rects.strip():
        raise ConversionError("请填写要涂黑的矩形坐标，每行一个：x0,y0,x1,y1")

    total = 0
    with fitz.open(input) as doc:
        for page in doc:
            rects: list = []
            if mode == "text":
                for word in keywords:
                    rects.extend(page.search_for(word))
            else:
                rects.extend(_parse_rect_specs(raw_rects, page))
            if not rects:
                continue
            for rect in rects:
                # fill 为黑色：被覆盖的图像区域会被替换为黑色像素
                page.add_redact_annot(rect, fill=(0, 0, 0))
            page.apply_redactions(
                images=fitz.PDF_REDACT_IMAGE_PIXELS,
                graphics=fitz.PDF_REDACT_LINE_ART_NONE,
                text=fitz.PDF_REDACT_TEXT_REMOVE,
            )
            total += len(rects)

        if total == 0:
            if mode == "text":
                raise ConversionError(
                    "没有找到要脱敏的文本。若文件是扫描件（没有文本层），"
                    "请先用「OCR 可搜索 PDF」生成带文本层的副本再脱敏")
            raise ConversionError("没有解析到有效的矩形坐标")

        out = ctx.output(_stem(input), output_suffix(ctx.type), "pdf")
        doc.save(str(out), garbage=4, deflate=True)
    return [out]


# ────────────────────────── 签名引擎（PyMuPDF） ──────────────────────────
#
# 「可见签名」：把签名图片或签名文字写到指定页的指定位置，并把签名人 / 日期
# 写进 PDF 元数据。
#
# 明确不做的事：**不提供 PKCS#7 数字证书签名**。那需要证书导入、密钥管理、
# 时间戳服务与合规验证，是一个独立量级的工程；与其做一个半吊子的，不如把
# 「可见签名，非数字证书签名」在文档里写清楚。


def _decode_image_payload(payload: str) -> bytes:
    """把前端传来的图片参数解成二进制。

    接受两种形态：完整 data URL（`data:image/png;base64,....`）
    与裸 base64 串。返回原始字节，失败时抛 ``ConversionError``。
    """
    import base64

    raw = (payload or "").strip()
    if not raw:
        raise ConversionError("请提供签名图片")
    if raw.startswith("data:"):
        _, _, raw = raw.partition(",")
    try:
        return base64.b64decode(raw, validate=False)
    except Exception as exc:  # noqa: BLE001 —— 统一转成用户可读的错误
        raise ConversionError("签名图片解析失败", details=str(exc))


def _sign_rect(page, position: str, custom: str, width: float, height: float):
    """根据位置标识计算签名矩形（PDF 坐标系，左上角为原点）。

    位置标识：`br`（右下，默认）/ `bl` / `tr` / `tl` / `custom`（用 `signRect`）。
    `custom` 的格式为 `x,y,w,h`，单位是 PDF 点。
    """
    pr = page.rect
    if position == "custom":
        parts = [p.strip() for p in (custom or "").replace("，", ",").split(",") if p.strip()]
        if len(parts) != 4:
            raise ConversionError("自定义坐标格式应为 x,y,w,h")
        try:
            x, y, w, h = (float(p) for p in parts)
        except ValueError as exc:
            raise ConversionError("自定义坐标含有非数字", details=str(exc))
        rect = fitz.Rect(x, y, x + w, y + h)
        clipped = rect & pr
        if clipped.is_empty:
            raise ConversionError("自定义坐标落在页面之外")
        return clipped

    margin_x = pr.width * 0.06
    margin_y = pr.height * 0.06
    x = pr.width - margin_x - width if position in ("br", "tr") else margin_x
    # PyMuPDF 的 y 轴向下（原点左上角），因此「顶部」是较小的 y
    y = margin_y if position in ("tl", "tr") else pr.height - margin_y - height
    return fitz.Rect(x, y, x + width, y + height)


async def _fitz_sign(ctx: JobContext) -> list[Path]:
    """在 PDF 上写入可见签名。"""
    input = _need_input(ctx, "PDF")
    mode = str(ctx.param("signMode", "text") or "text")
    signer = str(ctx.param("signerName") or "").strip()
    sign_date = str(ctx.param("signDate") or "").strip()

    if mode == "image":
        payload = _decode_image_payload(str(ctx.param("signImage") or ""))
    else:
        if not str(ctx.param("signText") or "").strip():
            raise ConversionError("请输入签名文字")
        if not signer:
            raise ConversionError("请填写签名人姓名")

    with fitz.open(input) as doc:
        total = doc.page_count
        page_no = int(ctx.param("signPage") or total)
        if page_no < 1 or page_no > total:
            raise ConversionError(f"页码 {page_no} 超出文档范围（共 {total} 页）")
        page = doc[page_no - 1]

        if mode == "image":
            rect = _sign_rect(page, str(ctx.param("signPosition", "br") or "br"),
                              str(ctx.param("signRect") or ""), 120, 45)
            page.insert_image(rect, stream=payload, keep_proportion=True, overlay=True)
        else:
            text = str(ctx.param("signText") or "").strip()
            rect = _sign_rect(page, str(ctx.param("signPosition", "br") or "br"),
                              str(ctx.param("signRect") or ""), 160, 40)
            page.insert_textbox(rect, text, fontsize=18,
                                fontname="china-s" if not text.isascii() else "helv",
                                align=fitz.TEXT_ALIGN_CENTER, overlay=True)

        # 签名人 / 日期写进 PDF 元数据，方便后续追溯
        meta = dict(doc.metadata or {})
        if signer:
            meta["author"] = signer
        if sign_date:
            meta["keywords"] = f"signed:{sign_date}"
        doc.set_metadata(meta)

        out = ctx.output(_stem(input), output_suffix(ctx.type), "pdf")
        doc.save(str(out), garbage=4, deflate=True)
    return [out]


# ────────────────────────── LibreOffice 引擎 ──────────────────────────

async def _soffice_convert(ctx: JobContext) -> list[Path]:
    input = _need_input(ctx, "Office / PDF 文件")
    soffice = require_tool("soffice")
    target = {"wordToPDF": "pdf", "excelToPDF": "pdf", "pptToPDF": "pdf",
              "pdfToWord": "docx", "pdfToExcel": "xlsx"}[ctx.type]
    profile = ctx.work_dir / "lo_profile"
    outbox = ctx.work_dir / "lo_output"
    outbox.mkdir(parents=True, exist_ok=True)
    args = ["--headless", f"-env:UserInstallation={profile.as_uri()}",
            "--convert-to", target, "--outdir", str(outbox), str(input)]
    await run_checked([soffice] + args)
    outputs = sorted(outbox.glob(f"*.{target}"))
    if not outputs:
        raise ConversionError("未生成输出文件",
                              details=f"LibreOffice 转换未产出 .{target}，请确认文件可被 LibreOffice 打开")
    outs = []
    for f in outputs:
        dest = ctx.output(_stem(input), output_suffix(ctx.type), target)
        shutil.move(str(f), dest)
        outs.append(dest)
    return outs


# ────────────────────────── Tesseract 引擎 ──────────────────────────

async def _tesseract_ocr(ctx: JobContext) -> list[Path]:
    input = _need_input(ctx, "PDF")
    pdftoppm, tesseract = require_tool("pdftoppm"), require_tool("tesseract")
    langs = str(ctx.param("ocrLanguages", "") or "").strip()
    stem = _stem(input)

    pages_dir = ctx.work_dir / "pages"
    pages_dir.mkdir(parents=True, exist_ok=True)
    await ctx.set_progress(0.1)
    await run_checked([pdftoppm, "-png", "-r", "150", str(input), str(pages_dir / stem)])

    page_images = sorted(pages_dir.glob(f"{stem}-*.png"), key=lambda p: p.name)
    if not page_images:
        raise ConversionError("未生成输出文件", details="pdftoppm 光栅化失败")
    merged = fitz.open()
    total = len(page_images)
    for i, img in enumerate(page_images):
        base = pages_dir / f"{stem}-ocr-{i}"
        args = [tesseract, str(img), str(base)]
        if langs:
            args += ["-l", langs]
        args.append("pdf")
        await run_checked(args)
        pdf_path = base.with_suffix(".pdf")
        with fitz.open(pdf_path) as d:
            merged.insert_pdf(d)
        await ctx.set_progress(0.1 + 0.8 * (i + 1) / total)
    out = ctx.output(stem, output_suffix(ctx.type), "pdf")
    merged.save(str(out))
    merged.close()
    await ctx.set_progress(0.9)
    return [out]


# ────────────────────────── Playwright 引擎（HTML→PDF） ──────────────────────────

async def _playwright_html_to_pdf(ctx: JobContext) -> list[Path]:
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        raise ToolMissing("playwright",
                          "pip install playwright && playwright install chromium")
    input = _need_input(ctx, "HTML 文件")
    out = ctx.output(_stem(input), output_suffix(ctx.type), "pdf")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        # 与桌面版一致：以 HTML 所在目录为 baseURL，相对路径资源可解析
        await page.goto(input.resolve().as_uri(), wait_until="load")
        await page.pdf(path=str(out), format="A4")
        await browser.close()
    return [out]


# ────────────────────────── DeepSeek 引擎 ──────────────────────────

_PROMPTS = {
    "pdfAISummary": (
        "你是专业的文档分析助手。根据用户提供的 PDF 正文，用简洁清晰的中文写出结构化摘要（含要点列表）。"
        "不要编造正文中不存在的内容。", "请为以下 PDF 正文生成摘要："),
    "pdfAITranslate": (
        "你是专业翻译。将用户提供的正文准确翻译为{lang}，保持段落结构，专有名词可保留原文并在括号注明。",
        "请将以下正文翻译为{lang}："),
    "pdfAIToMarkdown": (
        "你是文档结构化专家。将正文整理为规范的 Markdown（标题、列表、表格尽量还原），不要添加正文中没有的信息。",
        "请将以下 PDF 正文转为 Markdown："),
}


async def _deepseek_ai(ctx: JobContext) -> list[Path]:
    import httpx

    input = _need_input(ctx, "PDF")
    if input.suffix.lower() != ".pdf":
        raise ConversionError("AI 功能目前仅支持 PDF 文件")

    # 服务端 Key 优先，其次前端按次携带（桌面版 Keychain → 环境变量 / 前端输入）
    api_key = DEEPSEEK_API_KEY or ctx.param("apiKey") or ""
    if not api_key.strip():
        raise ConversionError("请先配置 DeepSeek API Key（服务器环境变量 DEEPSEEK_API_KEY 或页面设置）")

    pdftotext = require_tool("pdftotext")
    if not pdftotext:
        raise ToolMissing("pdftotext")
    tmp_txt = ctx.work_dir / "extract.txt"
    await ctx.set_progress(0.2)
    await run_checked([pdftotext, str(input), str(tmp_txt)])
    raw = tmp_txt.read_text("utf-8", errors="replace").strip()
    if not raw:
        raise ConversionError("未能从 PDF 提取文本，请尝试 OCR 或扫描质量更好的文件")

    max_chars = max(1000, int(ctx.param("aiMaxInputChars", 12000)))
    truncated = len(raw) > max_chars
    chunk = raw[:max_chars]

    system_tpl, user_tpl = _PROMPTS[ctx.type]
    suffix = output_suffix(ctx.type)
    lang = ctx.param("aiTargetLanguage", "简体中文")
    system = system_tpl.format(lang=lang)
    user = user_tpl.format(lang=lang) + chunk
    if truncated:
        user += "\n\n[注：以下为截断后的正文片段]"
    extra = ctx.param("aiCustomInstruction")
    if extra:
        user += f"\n\n用户附加要求：{extra}"

    await ctx.set_progress(0.4)
    body = {"model": DEEPSEEK_MODEL, "temperature": 0.3, "max_tokens": 4096,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}]}
    root = DEEPSEEK_BASE_URL.rstrip("/")
    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(f"{root}/v1/chat/completions", json=body,
                                 headers={"Authorization": f"Bearer {api_key}"})
    if resp.status_code != 200:
        try:
            msg = resp.json()["error"]["message"]
        except Exception:
            msg = f"HTTP {resp.status_code}"
        raise ConversionError(f"AI 请求失败: {msg}")
    content = (resp.json().get("choices") or [{}])[0].get("message", {}).get("content", "").strip()
    if not content:
        raise ConversionError("AI 请求失败: 模型返回空内容")

    await ctx.set_progress(0.9)
    out = ctx.output(_stem(input), suffix, "md")
    out.write_text(content, "utf-8")
    return [out]


ENGINES: dict[str, Callable[[JobContext], Awaitable[list[Path]]]] = {
    "pdfToPNG": _poppler_pdf_to_images,
    "pdfToJPEG": _poppler_pdf_to_images,
    "pdfToTIFF": _poppler_pdf_to_images,
    "pngToPDF": _fitz_image_to_pdf,
    "jpegToPDF": _fitz_image_to_pdf,
    "pdfToText": _poppler_pdf_to_text,
    "wordToPDF": _soffice_convert,
    "excelToPDF": _soffice_convert,
    "pptToPDF": _soffice_convert,
    "pdfToWord": _soffice_convert,
    "pdfToExcel": _soffice_convert,
    "htmlToPDF": _playwright_html_to_pdf,
    "compressPDF": _gs_compress,
    "mergePDF": _fitz_merge,
    "splitPDF": _qpdf_split,
    "rotatePDF": _fitz_rotate,
    "watermarkPDF": _fitz_watermark,
    "encryptPDF": _qpdf_encrypt,
    "decryptPDF": _qpdf_decrypt,
    "ocrSearchablePDF": _tesseract_ocr,
    "pdfAISummary": _deepseek_ai,
    "pdfAITranslate": _deepseek_ai,
    "pdfAIToMarkdown": _deepseek_ai,
    "deletePages": _fitz_delete_pages,
    "extractPages": _fitz_extract_pages,
    "reorderPages": _fitz_reorder_pages,
    "redactPDF": _fitz_redact,
    "signPDF": _fitz_sign,
}
