#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""基准测试 —— 回答竞品最常被拿来比的三个问题。

竞品普遍给性能数字（Stirling-PDF 明确强调内存占用），本项目此前零 benchmark，
无法回答「比 Stirling 快吗 / 一页几秒 / 内存多少」。本脚本补上这块。

测什么
----
只测**有外部进程开销**的三条路径——纯 Python 的活（PyMuPDF 页面操作等）
用 pytest 计时就够了，不必单列：

| 基准 | 忠实于哪条产品路径 | 外部工具 |
|---|---|---|
| PDF → PNG | `_poppler_pdf_to_images` | `pdftoppm` |
| OCR 可搜索 PDF | `_tesseract_ocr`（光栅化 + 逐页 OCR + 合并） | `pdftoppm` + `tesseract` |
| 压缩 | `_gs_compress`（Ghostscript ebook 档） | `gs` |
| 线性化 | `_qpdf_*` 的 qpdf 侧 | `qpdf` |

样本
----
固定生成 10 页 / 100 页两个样本（`bench/samples/`），**每次内容完全一致**，
因此数字可跨机器比较。中文优先：有 CJK 字体就用中文语料 + `chi_sim`，
没有就退回 ASCII 语料 + `eng`（保证任何机器都能跑）。

输出
----
一张 Markdown 表格：耗时、峰值内存（RSS）、产物大小。直接贴进 README 即可。

用法
----
    Scripts/bench.sh                 # 完整跑（10 页 + 100 页）
    Scripts/bench.sh --quick         # 只跑 10 页（CI 快速通道）
    Scripts/bench.sh --markdown      # 只输出 Markdown 表格（供 CI 存档）
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_DIR = ROOT / "bench" / "samples"
WORK_DIR = ROOT / "bench" / "work"

# 页面尺寸：A4 纵向（595 × 842 pt），与真实扫描件一致
PAGE_W, PAGE_H = 595, 842
# 光栅化 DPI —— 与产品默认一致（_poppler_pdf_to_images 用 150）
DPI = "150"

# 候选中文字体（按优先级）。找不到就退回 ASCII 语料
CJK_FONTS = [
    "/System/Library/Fonts/Supplemental/Songti.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
]

# 确定性语料：ASCII 版本（足够撑满一页，且任何机器都能渲染）
ASCII_CORPUS = [
    "The quick brown fox jumps over the lazy dog.",
    "Conversion benchmarks measure throughput and peak memory.",
    "Deterministic samples make numbers comparable across machines.",
    "Rasterisation dominates the cost of turning pages into images.",
    "Optical character recognition is the slowest stage by far.",
    "Compression ratios depend heavily on the source document.",
    "Linearisation optimises the file for progressive web viewing.",
]

# 确定性语料：中文版本
CJK_CORPUS = [
    "转换基准测试衡量吞吐与峰值内存占用。",
    "固定样本让不同机器上的数字具有可比性。",
    "页面光栅化通常是整个流程里最耗时的环节。",
    "光学字符识别的耗时明显高于其他阶段。",
    "压缩比很大程度上取决于源文档本身的内容。",
    "线性化优化面向网络渐进式查看的文件结构。",
    "本地运行意味着数据不会离开这台机器。",
]


@dataclass
class Result:
    """一次基准测量的结果。"""
    name: str
    pages: int
    tool: str
    elapsed: float = 0.0
    peak_rss_mb: float = 0.0
    output_mb: float = 0.0
    ok: bool = True
    note: str = ""
    extra: dict = field(default_factory=dict)


def log(message: str) -> None:
    print(message, file=sys.stderr, flush=True)


# ──────────────────────────── 样本生成 ────────────────────────────

def pick_cjk_font() -> str | None:
    """找到第一个可用的中文字体；没有则返回 None（退回 ASCII 语料）。"""
    for path in CJK_FONTS:
        if not Path(path).exists():
            continue
        try:
            import pymupdf
            font = pymupdf.Font(fontfile=path)
            if font.has_glyph(ord("测")):
                return path
        except Exception:
            continue
    return None


def build_sample(path: Path, pages: int, cjk_font: str | None) -> None:
    """生成一个确定性样本 PDF —— **扫描件形态**。

    为什么是位图而非文本：
    - 文本型（born-digital）PDF 根本不需要 OCR，测出来的 OCR 耗时没有意义；
    - 文本型 PDF 会把整个字体嵌进文件，压缩基准会被字体体积主导而失真。
    真实场景里要 OCR、要压缩的正是**扫描件**，所以样本做成每页一张图。

    生成方式：先画一张矢量页（文字 + 线条），再渲染成 150 DPI 位图，
    贴进新的一页 —— 于是得到「只有图像、没有文本层」的扫描件。
    """
    import pymupdf

    corpus = CJK_CORPUS if cjk_font else ASCII_CORPUS
    doc = pymupdf.open()
    for index in range(pages):
        # ── 第一步：画一张矢量页 ──
        source = pymupdf.open()
        page = source.new_page(width=PAGE_W, height=PAGE_H)
        page.draw_rect(pymupdf.Rect(36, 36, PAGE_W - 36, PAGE_H - 36),
                       color=(0.72, 0.76, 0.86), fill=(0.95, 0.96, 0.99))
        page.insert_text((60, 80), f"PDFConverter benchmark - page {index + 1} / {pages}",
                         fontname="helv", fontsize=11, color=(0.25, 0.3, 0.45))
        body = "\n".join(corpus[(index * 3 + i) % len(corpus)] for i in range(30))
        rect = pymupdf.Rect(60, 110, PAGE_W - 60, PAGE_H - 120)
        if cjk_font:
            page.insert_textbox(rect, body, fontname="cjk", fontsize=10.5,
                                fontfile=cjk_font, color=(0.1, 0.1, 0.15),
                                lineheight=1.6)
        else:
            page.insert_textbox(rect, body, fontname="helv", fontsize=10,
                                color=(0.1, 0.1, 0.15), lineheight=1.5)
        for i in range(6):
            y = 130 + i * 26
            page.draw_line(pymupdf.Point(60, y), pymupdf.Point(PAGE_W - 60, y),
                           color=(0.6, 0.65, 0.78), width=0.7)

        # ── 第二步：渲染成位图（模拟扫描）──
        pixmap = page.get_pixmap(dpi=150)
        jpeg = pixmap.tobytes("jpeg", jpg_quality=75)

        # ── 第三步：把位图贴进新的一页 → 无文本层的扫描件 ──
        scanned = doc.new_page(width=PAGE_W, height=PAGE_H)
        scanned.insert_image(pymupdf.Rect(0, 0, PAGE_W, PAGE_H), stream=jpeg)
        source.close()

    # 固定元数据，避免每次生成的文件因时间戳而不同
    doc.set_metadata({
        "title": "PDFConverter benchmark sample",
        "author": "PDFConverter",
        "subject": "deterministic benchmark fixture (scanned-like)",
        "keywords": "benchmark",
        "creator": "Scripts/bench.py",
        "producer": "Scripts/bench.py",
    })
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(path), garbage=0, deflate=False)
    doc.close()


def ensure_samples(pages_list: list[int], cjk_font: str | None) -> dict[int, Path]:
    """确保样本存在（已存在则复用，保证可比）。"""
    samples: dict[int, Path] = {}
    for pages in pages_list:
        path = SAMPLE_DIR / f"sample-{pages}.pdf"
        if not path.exists():
            log(f"  生成样本 {path.name}（{pages} 页）…")
            build_sample(path, pages, cjk_font)
        samples[pages] = path
    return samples


# ──────────────────────────── 测量 ────────────────────────────

def find_tool(name: str) -> str | None:
    """在 PATH 与常见安装位置里找外部工具。"""
    found = shutil.which(name)
    if found:
        return found
    extra = ["/opt/homebrew/bin", "/usr/local/bin", "/usr/bin", "/bin"]
    for directory in extra:
        candidate = Path(directory) / name
        if candidate.exists() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


def run_measured(cmd: list[str], cwd: Path | None = None) -> tuple[float, float, int]:
    """跑一条命令，返回 (耗时秒, 峰值 RSS MB, 退出码)。

    峰值内存用 `resource.getrusage(RUSAGE_CHILDREN)`——但它是**所有已结束子进程
    的最大值**，直接用会串味（上一条命令的峰值会污染下一条）。所以每条命令都在
    **独立的 Python 子进程**里跑（`--runner` 模式），让 rusage 各自独立。
    """
    runner = [sys.executable, str(Path(__file__).resolve()), "--runner", "--"] + cmd
    proc = subprocess.run(runner, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        return 0.0, 0.0, proc.returncode
    try:
        payload = json.loads(proc.stdout.strip().splitlines()[-1])
    except (json.JSONDecodeError, IndexError):
        return 0.0, 0.0, 1
    return payload["elapsed"], payload["maxrss_mb"], payload["returncode"]


def runner_mode(cmd: list[str]) -> int:
    """`--runner` 模式：跑一条命令并输出测量结果（JSON 一行）。"""
    import resource
    start = time.perf_counter()
    proc = subprocess.run(cmd, capture_output=True, text=True)
    elapsed = time.perf_counter() - start
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    # macOS 的 ru_maxrss 是字节，Linux 是 KB
    divisor = 1024 * 1024 if sys.platform == "darwin" else 1024
    print(json.dumps({
        "elapsed": round(elapsed, 3),
        "maxrss_mb": round(usage.ru_maxrss / divisor, 1),
        "returncode": proc.returncode,
    }))
    return 0


# ──────────────────────────── 各项基准 ────────────────────────────

def bench_rasterize(pdf: Path, pages: int) -> Result:
    """PDF → PNG（pdftoppm -png -r 150）。"""
    tool = find_tool("pdftoppm")
    if not tool:
        return Result("PDF → PNG", pages, "pdftoppm", ok=False,
                      note="未安装（brew install poppler）")
    out_dir = WORK_DIR / f"raster-{pages}"
    shutil.rmtree(out_dir, ignore_errors=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [tool, "-png", "-r", DPI, str(pdf), str(out_dir / "page")]
    elapsed, rss, code = run_measured(cmd)
    produced = len(list(out_dir.glob("*.png")))
    total = sum(f.stat().st_size for f in out_dir.glob("*.png"))
    return Result("PDF → PNG", pages, "pdftoppm", elapsed, rss,
                  output_mb=total / 1024 / 1024,
                  ok=(code == 0 and produced > 0),
                  note="" if code == 0 else f"退出码 {code}",
                  extra={"图片数": produced})


def bench_ocr(pdf: Path, pages: int, langs: str) -> Result:
    """OCR 可搜索 PDF（光栅化 → 逐页 tesseract → 合并），忠实于 _tesseract_ocr。"""
    pdftoppm = find_tool("pdftoppm")
    tesseract = find_tool("tesseract")
    if not pdftoppm or not tesseract:
        missing = []
        if not pdftoppm:
            missing.append("pdftoppm")
        if not tesseract:
            missing.append("tesseract")
        return Result("OCR 可搜索 PDF", pages, "pdftoppm + tesseract", ok=False,
                      note=f"未安装 {'、'.join(missing)}")

    work = WORK_DIR / f"ocr-{pages}"
    shutil.rmtree(work, ignore_errors=True)
    pages_dir = work / "pages"
    pages_dir.mkdir(parents=True, exist_ok=True)

    # 阶段一：光栅化
    elapsed1, rss1, code1 = run_measured(
        [pdftoppm, "-png", "-r", DPI, str(pdf), str(pages_dir / "page")])
    images = sorted(pages_dir.glob("*.png"))
    if code1 != 0 or not images:
        return Result("OCR 可搜索 PDF", pages, "pdftoppm + tesseract", ok=False,
                      note=f"光栅化失败（退出码 {code1}）")

    # 阶段二：逐页 OCR（每页单独计时，取最慢的一页作为代表）
    worst_elapsed, worst_rss = 0.0, 0.0
    total_ocr = 0.0
    for index, image in enumerate(images):
        # 基名必须**按页编号**——否则每页都写到同一个文件，互相覆盖
        base = work / f"out-{index:03d}"
        args = [tesseract, str(image), str(base)]
        if langs:
            args += ["-l", langs]
        args.append("pdf")
        e, r, code = run_measured(args)
        total_ocr += e
        worst_elapsed = max(worst_elapsed, e)
        worst_rss = max(worst_rss, r)
        if code != 0:
            return Result("OCR 可搜索 PDF", pages, "pdftoppm + tesseract", ok=False,
                          note=f"tesseract 退出码 {code}")

    # 阶段三：合并（PyMuPDF）
    import pymupdf
    merged = pymupdf.open()
    merged_count = 0
    skipped_parts = 0
    for pdf_part in sorted(work.glob("out-*.pdf")):
        try:
            with pymupdf.open(pdf_part) as d:
                merged.insert_pdf(d)
            merged_count += 1
        except Exception:
            # 单页产物损坏不该让整个基准崩掉——跳过并记账
            skipped_parts += 1
    out_pdf = work / "ocr-merged.pdf"
    merged.save(str(out_pdf))
    merged.close()

    return Result(
        "OCR 可搜索 PDF", pages, "pdftoppm + tesseract",
        elapsed=elapsed1 + total_ocr,
        peak_rss_mb=max(rss1, worst_rss),
        output_mb=out_pdf.stat().st_size / 1024 / 1024,
        ok=(merged_count > 0),
        note="" if merged_count > 0 else "没有任何一页 OCR 成功",
        extra={"光栅化": f"{elapsed1:.2f}s", "OCR 合计": f"{total_ocr:.2f}s",
               "最慢单页": f"{worst_elapsed:.2f}s",
               "合并页数": f"{merged_count}/{len(images)}"
               + (f"（跳过 {skipped_parts}）" if skipped_parts else "")},
    )


def bench_compress(pdf: Path, pages: int) -> Result:
    """Ghostscript 压缩（ebook 档），忠实于 _gs_compress。"""
    tool = find_tool("gs")
    if not tool:
        return Result("压缩（Ghostscript）", pages, "gs", ok=False,
                      note="未安装（brew install ghostscript）")
    out = WORK_DIR / f"compress-{pages}.pdf"
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [tool, "-sDEVICE=pdfwrite", "-dCompatibilityLevel=1.4",
           "-dPDFSETTINGS=/ebook", "-dNOPAUSE", "-dQUIET", "-dBATCH",
           f"-sOutputFile={out}", str(pdf)]
    elapsed, rss, code = run_measured(cmd)
    source_mb = pdf.stat().st_size / 1024 / 1024
    output_mb = out.stat().st_size / 1024 / 1024 if out.exists() else 0.0
    ratio = (output_mb / source_mb * 100) if source_mb else 0.0
    return Result("压缩（Ghostscript）", pages, "gs", elapsed, rss,
                  output_mb=output_mb,
                  ok=(code == 0 and out.exists()),
                  note="" if code == 0 else f"退出码 {code}",
                  extra={"压缩比": f"{ratio:.0f}%"})


def bench_qpdf(pdf: Path, pages: int) -> Result:
    """qpdf 线性化 + 对象流生成。"""
    tool = find_tool("qpdf")
    if not tool:
        return Result("线性化（qpdf）", pages, "qpdf", ok=False,
                      note="未安装（brew install qpdf）")
    out = WORK_DIR / f"linear-{pages}.pdf"
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [tool, "--linearize", "--object-streams=generate", str(pdf), str(out)]
    elapsed, rss, code = run_measured(cmd)
    return Result("线性化（qpdf）", pages, "qpdf", elapsed, rss,
                  output_mb=(out.stat().st_size / 1024 / 1024) if out.exists() else 0.0,
                  ok=(code == 0 and out.exists()),
                  note="" if code == 0 else f"退出码 {code}")


# ──────────────────────────── 输出 ────────────────────────────

def detect_langs(cjk: bool) -> str:
    """挑一组可用的 OCR 语言。"""
    tool = find_tool("tesseract")
    if not tool:
        return ""
    try:
        proc = subprocess.run([tool, "--list-langs"], capture_output=True, text=True,
                              timeout=30)
        available = {line.strip() for line in proc.stdout.splitlines()[1:] if line.strip()}
    except Exception:
        available = set()
    if not available:
        return ""
    wanted = ["chi_sim", "eng"] if cjk else ["eng"]
    picked = [lang for lang in wanted if lang in available]
    return "+".join(picked) if picked else ""


def environment_line() -> str:
    """描述测试环境——数字离开环境就没有意义。"""
    cpu = platform.processor() or platform.machine()
    cores = os.cpu_count() or 1
    system = f"{platform.system()} {platform.release()}"
    return f"{system} · {cpu} · {cores} 核 · Python {platform.python_version()}"


def render_markdown(results: list[Result]) -> str:
    """渲染 Markdown 表格。"""
    lines = [
        "| 基准 | 页数 | 工具 | 耗时 | 峰值内存 | 产物 | 备注 |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in results:
        if not r.ok:
            lines.append(f"| {r.name} | {r.pages} | {r.tool} | — | — | — | {r.note} |")
            continue
        extra = "；".join(f"{k} {v}" for k, v in r.extra.items())
        note = "；".join(x for x in (r.note, extra) if x)
        lines.append(
            f"| {r.name} | {r.pages} | {r.tool} | {r.elapsed:.2f}s | "
            f"{r.peak_rss_mb:.0f} MB | {r.output_mb:.2f} MB | {note} |"
        )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="PDFConverter 基准测试")
    parser.add_argument("--runner", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--quick", action="store_true", help="只跑 10 页样本")
    parser.add_argument("--markdown", action="store_true", help="只输出 Markdown 表格")
    args, rest = parser.parse_known_args()

    if args.runner:
        if "--" not in rest:
            print("用法：--runner -- <命令>", file=sys.stderr)
            return 2
        return runner_mode(rest[rest.index("--") + 1:])

    pages_list = [10] if args.quick else [10, 100]

    log(f"环境：{environment_line()}")
    cjk_font = pick_cjk_font()
    log(f"中文字体：{cjk_font or '（无，退回 ASCII 语料）'}")
    samples = ensure_samples(pages_list, cjk_font)
    langs = detect_langs(bool(cjk_font))
    log(f"OCR 语言：{langs or '（tesseract 不可用）'}")

    results: list[Result] = []
    for pages in pages_list:
        pdf = samples[pages]
        source_mb = pdf.stat().st_size / 1024 / 1024
        log(f"\n── {pages} 页样本（{source_mb:.2f} MB）")
        for bench in (bench_rasterize, bench_compress, bench_qpdf):
            result = bench(pdf, pages)
            results.append(result)
            log(f"   {result.name}: "
                f"{'跳过（' + result.note + ')' if not result.ok else f'{result.elapsed:.2f}s / {result.peak_rss_mb:.0f} MB'}")
        if pages == 10:  # 100 页 OCR 太慢，默认只对 10 页测 OCR
            result = bench_ocr(pdf, pages, langs)
            results.append(result)
            log(f"   {result.name}: "
                f"{'跳过（' + result.note + ')' if not result.ok else f'{result.elapsed:.2f}s / {result.peak_rss_mb:.0f} MB'}")

    markdown = render_markdown(results)
    if args.markdown:
        print(markdown)
    else:
        print()
        print(markdown)
        print()
        print(f"环境：{environment_line()}")
        print(f"样本：{SAMPLE_DIR.relative_to(ROOT)}（确定性生成，可复现）")

    # 工具缺失不算失败——如实报告缺哪一项即可，不阻断流水线
    skipped = [r.name for r in results if not r.ok]
    if skipped:
        log(f"（跳过 {len(skipped)} 项：{'、'.join(skipped)}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
