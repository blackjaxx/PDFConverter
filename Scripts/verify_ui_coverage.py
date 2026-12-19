#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验桌面端参数面板覆盖了全部转换分类。

## 为什么需要它

`ConversionOptionsView` 里有一个 `switch viewModel.selectedType.category`，
Swift 要求它**穷尽**所有 `ConversionCategory`。新增分类却忘了加对应分支，
App 就编不过。

这个疏漏真实发生过一次：新增 `.sign`（签名）分类时漏了参数面板分支，
CI 的「Build macOS app」直接报 `switch must be exhaustive`。
而本机 Xcode 工具链当时损坏、无法编译 SwiftUI 代码，问题只能在 CI 上暴露。

因此把这条规则做成静态校验：比对 `ConversionCategory` 的 case 列表
与参数面板 switch 里处理的 case 列表，差集非空即失败。

用法： python3 Scripts/verify_ui_coverage.py
退出码 0 = 全部通过。
"""
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TYPE_FILE = REPO_ROOT / "Packages/PDFConverterCore/Sources/PDFConverterCore/Models/ConversionType.swift"
OPTIONS_VIEW = REPO_ROOT / "PDFConverter/Views/ConversionOptionsView.swift"


def categories() -> list[str]:
    """从 ConversionCategory 枚举里取出全部 case 名。"""
    text = TYPE_FILE.read_text("utf-8")
    m = re.search(r"public enum ConversionCategory: String, CaseIterable[^{]*\{(.*?)\n\}", text, re.S)
    if not m:
        print("❌ 未能在 ConversionType.swift 中定位 ConversionCategory")
        sys.exit(1)
    return re.findall(r"case\s+([a-zA-Z]+)", m.group(1))


def handled_categories() -> set[str]:
    """取出参数面板 switch 里已处理的分类。

    注意 case 分支可以写成 `case .a, .b, .c:` 的合并形式，
    因此不能只匹配「紧跟冒号的那一个」——要把该行所有 `.name` 都算上。
    """
    text = OPTIONS_VIEW.read_text("utf-8")
    m = re.search(r"switch viewModel\.selectedType\.category \{(.*?)\n                \}", text, re.S)
    if not m:
        print("❌ 未能在 ConversionOptionsView.swift 中定位分类 switch")
        sys.exit(1)
    handled: set[str] = set()
    for case_line in re.findall(r"case\s+([^\n:]+):", m.group(1)):
        handled.update(re.findall(r"\.([a-zA-Z]+)", case_line))
    return handled


def main() -> int:
    cats = categories()
    handled = handled_categories()
    missing = [c for c in cats if c not in handled]
    extra = sorted(handled - set(cats))

    if missing or extra:
        print("✗ 校验失败：")
        if missing:
            print(f"   · 参数面板漏掉的分类：{', '.join(missing)}")
        if extra:
            print(f"   · 参数面板里不存在的分类：{', '.join(extra)}")
        print("\n   新增 ConversionCategory 后，务必在 ConversionOptionsView 的")
        print("   `switch viewModel.selectedType.category` 里补上对应分支。")
        return 1

    print(f"✓ 参数面板覆盖全部 {len(cats)} 个转换分类")
    for c in cats:
        print(f"   · {c}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
