#!/usr/bin/env python3
"""校验桌面端与 Web 端的产物文件名后缀保持一致。

背景（v0.6.1）：
  桌面版此前用 `_\\(ConversionType.rawValue)` 做后缀（产出 `报告_rotatePDF.pdf`、
  `报告_mergePDF.pdf`），Web 版用语义名（`报告_rotated.pdf`、`报告_merged.pdf`），
  同一份文件在两端转出不同名字，破坏了「转换引擎与桌面版一一对应」的承诺。

现在两处共用同一份定义：
  · Swift：`ConversionType.outputSuffix`
    （Packages/PDFConverterCore/Sources/PDFConverterCore/Models/ConversionType.swift）
  · Python：`OUTPUT_SUFFIX`（web/app/catalog.py）

本脚本解析两个来源，校验 key 集合一致、后缀值一致、且覆盖全部 28 种转换类型。

退出码 0 表示通过，非 0 表示有失败项。
"""
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

SWIFT_FILE = REPO_ROOT / "Packages/PDFConverterCore/Sources/PDFConverterCore/Models/ConversionType.swift"
PY_FILE = REPO_ROOT / "web/app/catalog.py"

# 全部转换类型（与 ConversionType 枚举、catalog.TYPES 三方一致）
EXPECTED_TYPES = [
    "pdfToPNG", "pdfToJPEG", "pdfToTIFF",
    "pngToPDF", "jpegToPDF",
    "pdfToText",
    "wordToPDF", "excelToPDF", "pptToPDF",
    "pdfToWord", "pdfToExcel",
    "htmlToPDF",
    "compressPDF",
    "mergePDF",
    "splitPDF",
    "rotatePDF",
    "watermarkPDF",
    "encryptPDF", "decryptPDF",
    "ocrSearchablePDF",
    "pdfAISummary", "pdfAITranslate", "pdfAIToMarkdown",
    "deletePages", "extractPages", "reorderPages",
    "redactPDF", "signPDF",
]

# 仅 Web 端提供的类型（受平台 API 限制，须显式登记，理由见下方注释）
WEB_ONLY_TYPES = [
    "redactPDF", "signPDF",
]


def parse_swift() -> dict[str, str]:
    """从 Swift 的 outputSuffix switch 语句里解析出 type → suffix 映射。"""
    text = SWIFT_FILE.read_text("utf-8")

    m = re.search(
        r"public var outputSuffix: String\s*\{\s*switch self\s*\{(.*?)\n\s*\}\s*\}",
        text,
        re.S,
    )
    if not m:
        print("❌ 未能在 ConversionType.swift 中定位 outputSuffix 属性")
        sys.exit(1)

    body = m.group(1)
    result: dict[str, str] = {}
    # 形如：case .pdfToPNG, .pdfToJPEG: return ""
    for case_line, value in re.findall(
        r"case\s+([^\n:]+?):\s*return\s+\"([^\"]*)\"", body
    ):
        for name in case_line.split(","):
            name = name.strip().lstrip(".")
            if name:
                result[name] = value
    return result


def parse_python() -> dict[str, str]:
    """从 Python 的 OUTPUT_SUFFIX 字典里解析出 type → suffix 映射。"""
    text = PY_FILE.read_text("utf-8")

    m = re.search(r"OUTPUT_SUFFIX:\s*dict\[str,\s*str\]\s*=\s*\{(.*?)\n\}", text, re.S)
    if not m:
        print("❌ 未能在 catalog.py 中定位 OUTPUT_SUFFIX 字典")
        sys.exit(1)

    body = m.group(1)
    result: dict[str, str] = {}
    for key, value in re.findall(r'"([A-Za-z0-9_]+)":\s*"([^"]*)"', body):
        result[key] = value
    return result


def main() -> int:
    print("═══ 产物文件名后缀一致性校验（桌面端 ↔ Web 端）═══\n")

    swift = parse_swift()
    py = parse_python()

    errors: list[str] = []

    # 0. 仅 Web 端提供的类型
    #
    # 绝大多数转换类型两端都有，但少数类型受平台 API 限制只在 Web 端提供，
    # 必须**显式登记**在这里，而不是悄悄放过——否则「两端能力一致」这句话
    # 就变成了无法验证的口号。
    #
    # 当前登记项：
    #   redactPDF —— 涂黑脱敏。PDFKit 的公开 API 没有 redaction 支持
    #              （已实测确认 PDFPage / PDFDocument 均无相关方法），
    #              桌面端用「画黑框」冒充涂黑会给出错误的安全承诺，
    #              因此仅在 Web 端用 PyMuPDF 的真删除实现。
    only_web_allowed = set(WEB_ONLY_TYPES)

    # 1. key 集合必须一致（允许登记在册的 Web-only 类型）
    only_swift = sorted(set(swift) - set(py) - only_web_allowed)
    only_py = sorted(set(py) - set(swift) - only_web_allowed)
    if only_swift:
        errors.append(f"仅 Swift 端定义：{', '.join(only_swift)}")
    if only_py:
        errors.append(f"仅 Python 端定义：{', '.join(only_py)}")

    # 2. 必须覆盖全部转换类型
    missing_swift = [t for t in EXPECTED_TYPES if t not in swift and t not in only_web_allowed]
    missing_py = [t for t in EXPECTED_TYPES if t not in py]
    if missing_swift:
        errors.append(f"Swift 端缺少类型：{', '.join(missing_swift)}")
    if missing_py:
        errors.append(f"Python 端缺少类型：{', '.join(missing_py)}")

    # 3. 后缀值必须逐一相同
    for t in EXPECTED_TYPES:
        if t in swift and t in py and swift[t] != py[t]:
            errors.append(f"{t}：Swift='{swift[t]}' ≠ Python='{py[t]}'")

    if errors:
        print("✗ 校验失败：")
        for e in errors:
            print(f"   · {e}")
        return 1

    note = f"（其中 {len(only_web_allowed)} 种仅 Web 端提供）" if only_web_allowed else ""
    print(f"✓ 两侧后缀定义一致，覆盖全部 {len(EXPECTED_TYPES)} 种转换类型{note}\n")
    print(f"{'类型':<22}{'后缀':<16}")
    print("─" * 38)
    for t in EXPECTED_TYPES:
        suffix = swift.get(t) or py.get(t) or ""
        marker = "  (仅 Web)" if t in only_web_allowed else ""
        print(f"{t:<22}{suffix or '(空)':<16}{marker}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
