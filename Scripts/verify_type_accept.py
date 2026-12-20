#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验「类型接受的输入扩展名」在桌面端与 Web 端一致。

为什么需要这个脚本？
`acceptedExtensions`（Swift）与 `accept`（Python）决定同一个语义：
**这类转换能吃什么格式的输入**。它有三处用途——桌面端拖拽过滤、
链式处理的目标类型计算、UI 的格式提示。两端各维护一份必然漂移：
一边加了 `.heic` 另一边没加，用户就会在某一端遇到「明明支持却报错」。

用法： python3 Scripts/verify_type_accept.py
退出码 0 = 全部通过。
"""
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SWIFT_FILE = REPO_ROOT / "Packages/PDFConverterCore/Sources/PDFConverterCore/Models/ConversionType.swift"
PY_FILE = REPO_ROOT / "web/app/catalog.py"


def declared_types() -> set[str]:
    """以枚举自身为准。两个平台同时漏掉一种类型时，仅比较扩展名表无法发现。"""
    text = SWIFT_FILE.read_text("utf-8")
    enum = re.search(r"^public enum ConversionType\b[^{]*\{(.*?)^}", text, re.M | re.S)
    if not enum:
        sys.exit("未能定位 ConversionType 枚举")
    # 只匹配枚举成员，排除下方 switch 使用的 case .name 分支。
    cases = re.findall(r"^\s*case[ \t]+(\w+(?:[ \t]*,[ \t]*\w+)*)", enum[1], re.M)
    if not cases:
        sys.exit("ConversionType 枚举中未找到任何 case")
    return {name.strip() for group in cases for name in group.split(",")}


def parse_swift() -> dict[str, list[str]]:
    """从 Swift 的 acceptedExtensions switch 里解析出 type → extensions。"""
    text = SWIFT_FILE.read_text("utf-8")
    m = re.search(
        r"public var acceptedExtensions: \[String\]\s*\{\s*switch self\s*\{(.*?)\n\s*\}\s*\}",
        text,
        re.S,
    )
    if not m:
        print("❌ 未能在 ConversionType.swift 中定位 acceptedExtensions 属性")
        sys.exit(1)

    body = m.group(1)
    result: dict[str, list[str]] = {}
    # case 分支可能跨多行（多个类型共享同一份扩展名列表），
    # 因此 case 部分允许换行；非贪婪 + 紧跟的 `return [...]` 保证匹配到正确的分支。
    for case_line, exts in re.findall(
        r"case\s+([\s\S]*?):\s*\n\s*return\s+\[([^\]]*)\]", body
    ):
        names = [n.strip().lstrip(".") for n in case_line.split(",") if n.strip()]
        values = [e.strip().strip('"') for e in exts.split(",") if e.strip()]
        for name in names:
            if name in result:
                sys.exit(f"acceptedExtensions 重复定义：{name}")
            result[name] = values
    return result


def parse_python() -> dict[str, list[str]]:
    """从 catalog.py 的 TYPES 表里解析出 type → accept。

    注意不能用「[^)]*」去匹配参数——类型显示名里带括号
    （例如 "AI 摘要 (DeepSeek)"），会把正则截断，导致那几个类型解析不到。
    因此改为**按条目切分**：先在每个 `ConversionType(` 前切开，
    再在单个条目里找 key 与 accept。
    """
    text = PY_FILE.read_text("utf-8")
    result: dict[str, list[str]] = {}
    for entry in re.split(r"(?=ConversionType\()", text):
        key_match = re.match(r'ConversionType\(\s*"(\w+)"', entry)
        if not key_match:
            continue
        accept_match = re.search(r"accept=\[([^\]]*)\]", entry)
        if not accept_match:
            sys.exit(f"Web 类型缺少 accept：{key_match[1]}")
        if key_match[1] in result:
            sys.exit(f"Web 类型重复定义：{key_match[1]}")
        values = [e.strip().strip("\"'") for e in accept_match.group(1).split(",") if e.strip()]
        result[key_match.group(1)] = values
    return result


# 仅 Web 端提供的类型（受平台 API 限制，理由见 verify_output_suffix.py）
WEB_ONLY_TYPES = ["redactPDF"]


def main() -> int:
    declared = declared_types()
    swift = parse_swift()
    py = parse_python()
    only_web_allowed = set(WEB_ONLY_TYPES)

    errors: list[str] = []

    for label, expected, actual in [
        ("acceptedExtensions", declared, set(swift)),
        ("Web TYPES", declared | only_web_allowed, set(py)),
    ]:
        if missing := sorted(expected - actual):
            errors.append(f"{label} 缺少：{', '.join(missing)}")
        if extra := sorted(actual - expected):
            errors.append(f"{label} 多出：{', '.join(extra)}")

    for key in sorted(declared & set(swift) & set(py)):
        if sorted(swift[key]) != sorted(py[key]):
            errors.append(f"{key}：Swift={swift[key]} ≠ Python={py[key]}")

    if errors:
        print("✗ 校验失败：")
        for e in errors:
            print(f"   · {e}")
        return 1

    note = f"（其中 {len(only_web_allowed)} 种仅 Web 端提供）" if only_web_allowed else ""
    print(f"✓ 两端扩展名白名单一致，覆盖全部 {len(swift)} 种类型{note}\n")
    print(f"{'类型':<22}{'接受的扩展名'}")
    print("─" * 46)
    for key in swift:
        print(f"{key:<22}{' '.join(swift[key])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
