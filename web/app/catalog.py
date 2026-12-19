"""转换类型目录 —— 桌面版 ConversionType / ConversionCategory 的 Web 移植。

类型键、分类、显示名与桌面版一一对应；参数描述符供前端动态渲染
（对应桌面版 ConversionOptionsView 的逐类型参数面板）。

国际化约定（服务端保持语言无关）：
  · 每个类型带 nameKey（如 "type.pdfToPNG"），分类带 nameKey（如 "cat.pdfToImage"），
    参数带 labelKey（如 "param.pageRange"），前端用语言包翻译；
  · nameKey 对应的语言包条目缺失时，前端回退到本文件里的中文原文，
    因此「语言包未加载」也能正常显示（不破坏既有 API 契约，仅新增字段）。
"""
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# 各分类显示名（对应 ConversionCategory.displayName）
CATEGORIES: list[tuple[str, str]] = [
    ("pdfToImage", "PDF → 图片"),
    ("imageToPDF", "图片 → PDF"),
    ("pdfToText", "PDF → 文本"),
    ("officeToPDF", "Office → PDF"),
    ("pdfToOffice", "PDF → Office"),
    ("htmlToPDF", "网页"),
    ("compress", "优化"),
    ("merge", "页面"),
    ("split", "页面"),
    ("rotate", "编辑"),
    ("watermark", "编辑"),
    ("encrypt", "安全"),
    ("decrypt", "安全"),
    ("ocr", "OCR"),
    ("ai", "AI (DeepSeek)"),
    ("pageManage", "页面管理"),
    ("sign", "签名"),
]

# 分类 → 语言包 key（前端据此翻译；缺失时回退 display 原文）
CATEGORY_NAME_KEYS: dict[str, str] = {
    "pdfToImage": "cat.pdfToImage",
    "imageToPDF": "cat.imageToPDF",
    "pdfToText": "cat.pdfToText",
    "officeToPDF": "cat.officeToPDF",
    "pdfToOffice": "cat.pdfToOffice",
    "htmlToPDF": "cat.htmlToPDF",
    "compress": "cat.compress",
    "merge": "cat.merge",
    "split": "cat.split",
    "rotate": "cat.rotate",
    "watermark": "cat.watermark",
    "encrypt": "cat.encrypt",
    "decrypt": "cat.decrypt",
    "ocr": "cat.ocr",
    "ai": "cat.ai",
    "pageManage": "cat.pageManage",
    "sign": "cat.sign",
}


def category_name_key(cat_key: str) -> str:
    """分类的语言包 key；未知分类返回空串（前端回退到 display 原文）。"""
    return CATEGORY_NAME_KEYS.get(cat_key, "")

# 各分类的参数描述符（前端据此渲染参数面板）
PARAM_DEFS: dict[str, list[dict[str, Any]]] = {
    "pdfToImage": [
        {"key": "dpi", "label": "DPI", "labelKey": "param.dpi", "type": "stepper",
         "min": 72, "max": 600, "step": 25, "default": 150},
        {"key": "pageRange", "label": "页码范围", "labelKey": "param.pageRange", "type": "range"},
        {"key": "jpegQuality", "label": "JPEG 质量", "labelKey": "param.jpegQuality",
         "type": "stepper", "min": 10, "max": 100,
         "step": 5, "default": 85, "onlyFor": "pdfToJPEG", "unit": "%"},
    ],
    "imageToPDF": [],
    "pdfToText": [{"key": "pageRange", "label": "页码范围",
                   "labelKey": "param.pageRange", "type": "range"}],
    "officeToPDF": [],
    "pdfToOffice": [],
    "htmlToPDF": [],
    "compress": [
        {"key": "compressionLevel", "label": "压缩档位", "labelKey": "param.compressionLevel",
         "type": "select",
         "options": [["screen", "屏幕（最小）"], ["ebook", "电子书（推荐）"], ["printer", "打印"],
                     ["prepress", "印前"], ["default", "默认（接近原质量）"]],
         "optionKeys": {"screen": "param.compressionLevel.screen",
                        "ebook": "param.compressionLevel.ebook",
                        "printer": "param.compressionLevel.printer",
                        "prepress": "param.compressionLevel.prepress",
                        "default": "param.compressionLevel.default"},
         "default": "ebook"},
    ],
    "merge": [],
    "split": [],
    "rotate": [
        {"key": "rotationDegrees", "label": "旋转角度", "labelKey": "param.rotationDegrees",
         "type": "select",
         "options": [[90, "90°"], [180, "180°"], [270, "270°"]], "default": 90},
    ],
    "watermark": [
        {"key": "watermarkText", "label": "水印文字", "labelKey": "param.watermarkText",
         "type": "text", "placeholder": "请输入水印文字",
         "placeholderKey": "param.watermarkText.ph"},
        {"key": "watermarkFontSize", "label": "字号", "labelKey": "param.watermarkFontSize",
         "type": "stepper", "min": 12, "max": 72,
         "step": 4, "default": 24},
    ],
    "encrypt": [{"key": "password", "label": "密码", "labelKey": "param.password",
                 "type": "password"}],
    "decrypt": [{"key": "password", "label": "密码", "labelKey": "param.password",
                 "type": "password"}],
    "security": [
        {"key": "redactMode", "label": "脱敏方式", "labelKey": "param.redactMode",
         "type": "select", "onlyFor": "redactPDF",
         "options": [["text", "按关键词"], ["rects", "按坐标"]],
         "optionKeys": {"text": "param.redactMode.text", "rects": "param.redactMode.rects"},
         "default": "text"},
        {"key": "redactText", "label": "脱敏关键词", "labelKey": "param.redactText",
         "type": "text", "onlyFor": "redactPDF",
         "placeholder": "身份证号,手机号", "placeholderKey": "param.redactText.ph"},
        {"key": "redactRects", "label": "矩形坐标", "labelKey": "param.redactRects",
         "type": "text", "onlyFor": "redactPDF",
         "placeholder": "每行一个 x0,y0,x1,y1", "placeholderKey": "param.redactRects.ph"},
    ],
    "ocr": [{"key": "ocrLanguages", "label": "OCR 语言", "labelKey": "param.ocrLanguages",
             "type": "chips",
             "default": "chi_sim+eng", "placeholder": "chi_sim+eng",
             "options": [["chi_sim+eng", "简体+英文"], ["eng", "纯英文"],
                         ["chi_tra+eng", "繁体+英文"], ["jpn+eng", "日文+英文"]],
             "optionKeys": {"chi_sim+eng": "param.ocrLanguages.zhEn",
                            "eng": "param.ocrLanguages.enOnly",
                            "chi_tra+eng": "param.ocrLanguages.zhTwEn",
                            "jpn+eng": "param.ocrLanguages.jaEn"}}],
    "sign": [
        {"key": "signMode", "label": "签名方式", "labelKey": "param.signMode",
         "type": "select", "onlyFor": "signPDF",
         "options": [["image", "签名图片"], ["text", "文字签名"]],
         "optionKeys": {"image": "param.signMode.image", "text": "param.signMode.text"},
         "default": "image"},
        {"key": "signImage", "label": "签名图片", "labelKey": "param.signImage",
         "type": "image", "onlyFor": "signPDF",
         "placeholderKey": "param.signImage.ph"},
        {"key": "signText", "label": "签名文字", "labelKey": "param.signText",
         "type": "text", "onlyFor": "signPDF",
         "placeholder": "张三", "placeholderKey": "param.signText.ph"},
        {"key": "signerName", "label": "签名人", "labelKey": "param.signerName",
         "type": "text", "onlyFor": "signPDF",
         "placeholder": "张三", "placeholderKey": "param.signerName.ph"},
        {"key": "signDate", "label": "签名日期", "labelKey": "param.signDate",
         "type": "date", "onlyFor": "signPDF"},
        {"key": "signPage", "label": "签名页码", "labelKey": "param.signPage",
         "type": "stepper", "onlyFor": "signPDF",
         "min": 1, "max": 9999, "step": 1, "default": 0},
        {"key": "signPosition", "label": "签名位置", "labelKey": "param.signPosition",
         "type": "select", "onlyFor": "signPDF",
         "options": [["br", "右下"], ["bl", "左下"], ["tr", "右上"], ["tl", "左上"]],
         "optionKeys": {"br": "param.signPosition.br", "bl": "param.signPosition.bl",
                        "tr": "param.signPosition.tr", "tl": "param.signPosition.tl"},
         "default": "br"},
    ],
    "pageManage": [
        {"key": "pageSelection", "label": "页码", "labelKey": "param.pageSelection",
         "type": "text", "placeholder": "1-3,5",
         "placeholderKey": "param.pageSelection.ph",
         # onlyFor 支持列表：删除页与提取页共用同一个「页码」参数
         "onlyFor": ["deletePages", "extractPages"]},
        {"key": "pageOrder", "label": "页面顺序", "labelKey": "param.pageOrder",
         "type": "text", "placeholder": "5,1,3",
         "placeholderKey": "param.pageOrder.ph",
         "onlyFor": "reorderPages"},
    ],
    "ai": [
        {"key": "aiTargetLanguage", "label": "翻译语言", "labelKey": "param.aiTargetLanguage",
         "type": "select",
         "options": [["简体中文", "简体中文"], ["English", "English"], ["日本語", "日本語"]],
         "optionKeys": {"简体中文": "param.aiTargetLanguage.zhHans",
                        "English": "param.aiTargetLanguage.en",
                        "日本語": "param.aiTargetLanguage.ja"},
         "default": "简体中文", "onlyFor": "pdfAITranslate"},
        {"key": "aiMaxInputChars", "label": "字符上限", "labelKey": "param.aiMaxInputChars",
         "type": "stepper", "min": 2000, "max": 50000,
         "step": 1000, "default": 12000},
        {"key": "aiCustomInstruction", "label": "附加指令", "labelKey": "param.aiCustomInstruction",
         "type": "text", "placeholder": "例如：请用表格呈现",
         "placeholderKey": "param.aiCustomInstruction.ph"},
    ],
}


@dataclass
class ConversionType:
    key: str
    category: str
    display: str
    engine: str                 # 引擎标识（对应桌面版 EngineKind）
    engine_display: str
    multiple: bool = False      # 是否允许多选文件
    tool: str | None = None     # 依赖的 CLI 工具（None = 纯 Python / 特殊判断）
    tool2: str | None = None    # 部分类型依赖两个工具（如 OCR）
    needs_key: bool = False     # 是否需要 DeepSeek Key
    accept: list[str] = field(default_factory=list)  # 允许的文件扩展名（空 = 不限）

    @property
    def name_key(self) -> str:
        """语言包 key（如 "type.pdfToPNG"）；前端据此翻译，缺失时回退 display 原文。"""
        return f"type.{self.key}"

    def params(self) -> list[dict[str, Any]]:
        return PARAM_DEFS.get(self.category, [])


TYPES: list[ConversionType] = [
    ConversionType("pdfToPNG", "pdfToImage", "PDF → PNG", "poppler", "Poppler", tool="pdftoppm", accept=[".pdf"]),
    ConversionType("pdfToJPEG", "pdfToImage", "PDF → JPEG", "poppler", "Poppler", tool="pdftoppm", accept=[".pdf"]),
    ConversionType("pdfToTIFF", "pdfToImage", "PDF → TIFF", "poppler", "Poppler", tool="pdftoppm", accept=[".pdf"]),
    ConversionType("pngToPDF", "imageToPDF", "PNG → PDF", "pymupdf", "PyMuPDF", multiple=True, accept=[".png"]),
    ConversionType("jpegToPDF", "imageToPDF", "JPEG → PDF", "pymupdf", "PyMuPDF", multiple=True, accept=[".jpg", ".jpeg"]),
    ConversionType("pdfToText", "pdfToText", "PDF → 文本", "poppler", "Poppler", tool="pdftotext", accept=[".pdf"]),
    ConversionType("wordToPDF", "officeToPDF", "Word → PDF", "libreOffice", "LibreOffice", tool="soffice", accept=[".docx", ".doc", ".rtf", ".odt", ".txt"]),
    ConversionType("excelToPDF", "officeToPDF", "Excel → PDF", "libreOffice", "LibreOffice", tool="soffice", accept=[".xlsx", ".xls", ".csv", ".ods"]),
    ConversionType("pptToPDF", "officeToPDF", "PPT → PDF", "libreOffice", "LibreOffice", tool="soffice", accept=[".pptx", ".ppt", ".odp"]),
    ConversionType("pdfToWord", "pdfToOffice", "PDF → Word", "libreOffice", "LibreOffice", tool="soffice", accept=[".pdf"]),
    ConversionType("pdfToExcel", "pdfToOffice", "PDF → Excel", "libreOffice", "LibreOffice", tool="soffice", accept=[".pdf"]),
    ConversionType("htmlToPDF", "htmlToPDF", "HTML → PDF", "playwright", "Playwright", accept=[".html", ".htm"]),
    ConversionType("compressPDF", "compress", "压缩 PDF", "ghostscript", "Ghostscript", tool="gs", accept=[".pdf"]),
    ConversionType("mergePDF", "merge", "合并 PDF", "pymupdf", "PyMuPDF", multiple=True, accept=[".pdf"]),
    ConversionType("splitPDF", "split", "拆分 PDF", "qpdf", "qpdf", tool="qpdf", accept=[".pdf"]),
    ConversionType("rotatePDF", "rotate", "旋转页面", "pymupdf", "PyMuPDF", accept=[".pdf"]),
    ConversionType("watermarkPDF", "watermark", "添加水印", "pymupdf", "PyMuPDF", accept=[".pdf"]),
    ConversionType("encryptPDF", "encrypt", "加密 PDF", "qpdf", "qpdf", tool="qpdf", accept=[".pdf"]),
    ConversionType("decryptPDF", "decrypt", "解密 PDF", "qpdf", "qpdf", tool="qpdf", accept=[".pdf"]),
    ConversionType("ocrSearchablePDF", "ocr", "OCR 可搜索 PDF", "tesseract", "Tesseract",
                   tool="tesseract", tool2="pdftoppm", accept=[".pdf"]),
    ConversionType("pdfAISummary", "ai", "AI 摘要 (DeepSeek)", "deepSeek", "DeepSeek", needs_key=True, accept=[".pdf"]),
    ConversionType("pdfAITranslate", "ai", "AI 翻译 (DeepSeek)", "deepSeek", "DeepSeek", needs_key=True, accept=[".pdf"]),
    ConversionType("pdfAIToMarkdown", "ai", "AI → Markdown (DeepSeek)", "deepSeek", "DeepSeek", needs_key=True, accept=[".pdf"]),
    ConversionType("deletePages", "pageManage", "删除页面", "pymupdf", "PyMuPDF", accept=[".pdf"]),
    ConversionType("extractPages", "pageManage", "提取页面", "pymupdf", "PyMuPDF", accept=[".pdf"]),
    ConversionType("reorderPages", "pageManage", "重排页面", "pymupdf", "PyMuPDF", accept=[".pdf"]),
    ConversionType("redactPDF", "security", "涂黑脱敏", "pymupdf", "PyMuPDF", accept=[".pdf"]),
    ConversionType("signPDF", "sign", "添加签名", "pymupdf", "PyMuPDF", accept=[".pdf"]),
]

TYPES_BY_KEY = {t.key: t for t in TYPES}


# 产物文件名后缀（跨端共用的唯一命名来源）
#
# v0.6.1 修复：此前 Web 版各处硬编码后缀（"_merged" / "_rotated" …），
# 桌面版用 `_\(rawValue)`（"_mergePDF" / "_rotatePDF" …），同一份文件在两端
# 转出不同名字。现在两边共用同一份定义：
#   · Swift 侧：`ConversionType.outputSuffix`
#     （Packages/PDFConverterCore/Sources/PDFConverterCore/Models/ConversionType.swift）
#   · Python 侧：本表
# 两处必须保持同步，由 `Scripts/verify_output_suffix.py` 校验。
#
# 约定：
#   · PDF → 图片由 Poppler 按 `原名-页码.扩展名` 命名，无需后缀
#   · Office → PDF 输出与源文件同名但扩展名不同（`报告.docx` → `报告.pdf`），
#     是转换器的通用惯例，也与 Web 版既有行为一致
OUTPUT_SUFFIX: dict[str, str] = {
    "pdfToPNG": "",
    "pdfToJPEG": "",
    "pdfToTIFF": "",
    "pngToPDF": "_merged",
    "jpegToPDF": "_merged",
    "pdfToText": "_text",
    "wordToPDF": "",
    "excelToPDF": "",
    "pptToPDF": "",
    "pdfToWord": "",
    "pdfToExcel": "",
    "htmlToPDF": "",
    "compressPDF": "_compressed",
    "mergePDF": "_merged",
    "splitPDF": "_split",
    "rotatePDF": "_rotated",
    "watermarkPDF": "_watermarked",
    "encryptPDF": "_encrypted",
    "decryptPDF": "_decrypted",
    "ocrSearchablePDF": "_ocr",
    "pdfAISummary": "_summary",
    "pdfAITranslate": "_translated",
    "pdfAIToMarkdown": "_md",
    "deletePages": "_pagesRemoved",
    "extractPages": "_extracted",
    "reorderPages": "_reordered",
    "redactPDF": "_redacted",
    "signPDF": "_signed",
}


def output_suffix(type_key: str) -> str:
    """取该类型的产物文件名后缀；未知类型返回空串。"""
    return OUTPUT_SUFFIX.get(type_key, "")


def type_brief(t: ConversionType, tool_status: dict[str, bool], has_server_key: bool) -> dict[str, Any]:
    """序列化为前端所需的类型描述（含可用性判断，对应 isBackendAvailable）。

    国际化：额外给出 nameKey / unavailableReasonKey，前端用语言包翻译；
    语言包缺失时回退本函数返回的中文原文，保证「未加载语言包也能正常显示」。
    """
    reason_key = ""
    if t.tool and not tool_status.get(t.tool):
        available, reason, reason_key = False, f"缺少工具 {t.tool}", "reason.missingTool"
    elif t.tool2 and not tool_status.get(t.tool2):
        available, reason, reason_key = False, f"缺少工具 {t.tool2}", "reason.missingTool"
    elif t.key == "htmlToPDF" and not tool_status.get("playwright"):
        available = False
        reason = "未安装 playwright（pip install playwright && playwright install chromium）"
        reason_key = "reason.playwrightMissing"
    elif t.needs_key and not (has_server_key or True):
        # 前端可自带 Key，因此 AI 类型始终可选，缺少服务端 Key 时提示
        available, reason, reason_key = True, "", ""
    else:
        available, reason, reason_key = True, "", ""
    return {
        "key": t.key,
        "category": t.category,
        "display": t.display,
        "nameKey": t.name_key,
        "engine": t.engine,
        "engineDisplay": t.engine_display,
        "multiple": t.multiple,
        "available": available,
        "unavailableReason": reason,
        "unavailableReasonKey": reason_key,
        "needsKey": t.needs_key,
        "tool": t.tool,
        "tool2": t.tool2,
        "accept": t.accept,
        "params": t.params(),
    }


def next_actions_for(filename: str) -> list[dict[str, Any]]:
    """列出「这个产物还能拿去做什么」——链式处理的可选目标类型。

    规则很简单：产物的扩展名落在目标类型的 ``accept`` 列表里，就能作为它的输入。
    例如产物是 ``报告_compressed.pdf``，那么所有接受 ``.pdf`` 的类型
    （转图片、转文本、压缩、加密、OCR、涂黑、签名……）都能接着用。

    前端据此在产物旁给出「继续转换」的下拉选项，
    省去用户「下载 → 再上传」这一轮往返。
    """
    ext = Path(filename).suffix.lower()
    if not ext:
        return []
    return [{"type": t.key, "display": t.display}
            for t in TYPES if ext in t.accept]
