#!/usr/bin/env python3
"""检查 App 层文件是否正确导入 Core 模块。

背景
----
App target 与 `PDFConverterCore` 是两个独立的 Swift 模块。App 层代码要用
Core 里的公开类型（`L10n`、`JobOrchestrator`、`AppLogger` …），必须显式
写 `import PDFConverterCore`。

这个缺陷非常隐蔽：App target 内部的文件互相可见，所以本地把整个 App 层
用 `swiftc` 一次性编译时**不会报错**——只有 Xcode 按 target 编译才会炸，
报 `cannot find 'L10n' in scope`。仓库里曾有 5 个文件缺 import，全部是
「文件在磁盘上、也在 target 里，但从未被 Xcode 编译成功过」的产物。

用法
----
    python3 Scripts/verify_app_imports.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP_DIR = ROOT / "PDFConverter"
CORE_MODULE = "PDFConverterCore"

# Core 包里对外公开、App 层会用到的类型。
# 新增 Core 公共 API 时往这里补一项即可。
CORE_SYMBOLS = [
    "L10n",
    "AppLogger",
    "ConversionError",
    "ConversionJob",
    "ConversionParameters",
    "ConversionResult",
    "ConversionType",
    "EngineKind",
    "JobOrchestrator",
    "ProcessRunner",
    "ToolLocator",
]

# 出现在字符串字面量 / 注释里也算命中，会造成误报。
# 这里做基本的排除：只匹配标识符边界且不在引号内的用法。
IDENT_RE = re.compile(r"\b(" + "|".join(CORE_SYMBOLS) + r")\b")


def strip_literals_and_comments(src: str) -> str:
    """去掉字符串字面量与注释，避免把文案里的符号名当成代码引用。"""
    out = []
    i = 0
    n = len(src)
    while i < n:
        c = src[i]
        if c == '"':
            # 跳过字符串（含转义）
            i += 1
            while i < n:
                if src[i] == "\\":
                    i += 2
                    continue
                if src[i] == '"':
                    i += 1
                    break
                i += 1
            continue
        if src == "//" or src.startswith("//", i):
            j = src.find("\n", i)
            i = n if j < 0 else j
            continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        out.append(c)
        i += 1
    return "".join(out)


def main() -> int:
    if not APP_DIR.is_dir():
        print(f"❌ 找不到 App 目录：{APP_DIR}", file=sys.stderr)
        return 2

    files = sorted(APP_DIR.rglob("*.swift"))
    if not files:
        print("❌ App 目录为空", file=sys.stderr)
        return 2

    problems: list[tuple[Path, list[str]]] = []
    checked = 0

    for path in files:
        src = path.read_text(encoding="utf-8")
        if f"import {CORE_MODULE}" in src:
            continue  # 已导入，跳过
        code = strip_literals_and_comments(src)
        used = sorted(set(IDENT_RE.findall(code)))
        if used:
            problems.append((path, used))

    # 反向检查：导入了 Core 但一个 Core 符号都没用到 —— 只是冗余，不算错误，
    # 但可能是误加的 import。这里只提示，不失败。
    redundant = []
    for path in files:
        src = path.read_text(encoding="utf-8")
        if f"import {CORE_MODULE}" not in src:
            continue
        code = strip_literals_and_comments(src)
        if not IDENT_RE.search(code):
            redundant.append(path)

    print(f"检查 {len(files)} 个 App 层 Swift 文件")
    if problems:
        print(f"\n❌ {len(problems)} 个文件使用了 Core 符号但缺少 `import {CORE_MODULE}`：")
        for path, used in problems:
            rel = path.relative_to(ROOT)
            print(f"   {rel}  →  {', '.join(used)}")
        print(
            f"\nApp target 与 {CORE_MODULE} 是独立模块，不导入就无法引用其公开类型。"
            "\n本地把整个 App 层一次性 swiftc 编译不会报错（文件互相可见），"
            "只有 Xcode 按 target 编译才会暴露——所以这个检查必须单独跑。"
        )
        return 1

    print(f"✅ 所有使用 Core 符号的文件都已导入 {CORE_MODULE}")

    if redundant:
        print(f"\n（提示）{len(redundant)} 个文件导入了 {CORE_MODULE} 但未直接使用其符号：")
        for path in redundant:
            print(f"   {path.relative_to(ROOT)}")

    checked = len(files)
    print(f"\n共检查 {checked} 个文件")
    return 0


if __name__ == "__main__":
    sys.exit(main())
