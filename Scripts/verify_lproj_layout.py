#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本地化资源落地结构校验（桌面端 .lproj + 门面页 lang/*.js）。

存在的原因：桌面端用 `L10n` 通过
`bundle.path(forResource: "<lang>.lproj", ofType: "lproj")` 显式定位语言包，
这要求 Xcode 的 Copy Bundle Resources 把每个语言包产出为
    Contents/Resources/<lang>.lproj/Localizable.strings
如果 project.pbxproj 里的 PBXVariantGroup 子项 path 写成了目录（如 `xx.lproj`）
而不是文件（`xx.lproj/Localizable.strings`），构建会报错、运行时也会找不到语言包。

本脚本在无法运行 xcodebuild 的环境（如只有 Command Line Tools）下，
静态推演 pbxproj 的资源拷贝布局并核对磁盘文件，供提交前自查。

用法： python3 Scripts/verify_lproj_layout.py
退出码 0 表示通过，非 0 表示失败。
"""
import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PBXPROJ = os.path.join(REPO_ROOT, "PDFConverter.xcodeproj", "project.pbxproj")
RESOURCES = os.path.join(REPO_ROOT, "PDFConverter", "Resources")
VARIANT_NAME = "Localizable.strings"

EXPECTED = [
    "zh-Hans", "zh-Hant", "en", "ja", "ko",
    "ru", "fr", "es", "de", "pt-BR", "it",
]

failures = []


def parse_variant_children(text):
    """从 pbxproj 里取出 PBXVariantGroup 的子项 (id, 名字)。"""
    children = []
    in_vg = False
    for line in text.split("\n"):
        if "isa = PBXVariantGroup" in line:
            in_vg = True
            continue
        if in_vg:
            if "children = (" in line:
                continue
            if ");" in line:
                break
            m = re.match(r"\s*([A-Z0-9]+) /\* (.+?) \*/,", line)
            if m:
                children.append((m.group(1), m.group(2)))
    return children


def main():
    if not os.path.exists(PBXPROJ):
        print(f"找不到 {PBXPROJ}", file=sys.stderr)
        return 2

    text = open(PBXPROJ, encoding="utf-8").read()

    # 1) 收集全部 PBXFileReference
    refs = {}
    for m in re.finditer(
        r"([A-Z0-9]+) /\* ([^*]*?) \*/ = \{isa = PBXFileReference;(.*?)\};", text, re.S
    ):
        refs[m.group(1)] = (m.group(2).strip(), m.group(3))

    # 2) 取 PBXVariantGroup 的子项
    children = parse_variant_children(text)
    print(f"PBXVariantGroup 子项：{len(children)} 个\n")

    if len(children) != len(EXPECTED):
        failures.append(f"variant group 子项应为 {len(EXPECTED)} 个，实际 {len(children)} 个")

    # 3) 逐项核对：path 必须指向 .strings 文件，且磁盘上存在
    seen = []
    for uid, name in children:
        label = name.replace(".lproj", "")
        seen.append(label)
        _, body = refs.get(uid, ("", ""))
        pm = re.search(r'path = "([^"]*)"|path = ([^";]*);', body)
        if not pm:
            failures.append(f"{name}: 解析不到 path")
            continue
        # 两种写法都要正确取出：带引号的整体匹配，或不带引号的直到分号
        path = (pm.group(1) if pm.group(1) is not None else pm.group(2)).strip()
        if not path.endswith(".lproj/Localizable.strings"):
            failures.append(
                f"{name}: path 应指向 .strings 文件，实际为 {path}"
                "（写成目录会导致 Copy Bundle Resources 报错）"
            )
        src = os.path.join(RESOURCES, path)
        if not os.path.exists(src):
            failures.append(f"{name}: 源文件不存在 {path}")
        print(f"  {name:16s} {path}")

    missing = set(EXPECTED) - set(seen)
    if missing:
        failures.append(f"缺少语言包：{sorted(missing)}")

    # 4) knownRegions 必须覆盖全部语言
    km = re.search(r"knownRegions = \((.*?)\);", text, re.S)
    regions = []
    if km:
        regions = [
            x.strip().strip(",").strip('"')
            for x in km.group(1).replace("\n", "").split(",")
            if x.strip()
        ]
    print(f"\nknownRegions（{len(regions)}）：{regions}")
    for lang in EXPECTED:
        if lang not in regions:
            failures.append(f"knownRegions 缺少 {lang}")

    # 5) Resources build phase 必须包含该 variant group
    bp = re.search(r"PBXResourcesBuildPhase.*?files = \((.*?)\);", text, re.S)
    if not bp or "Localizable.strings" not in bp.group(1):
        failures.append("Resources build phase 未包含 Localizable.strings variant group")

    print()
    if failures:
        print("发现问题：")
        for f in failures:
            print(f"  [FAIL] {f}")
        return 1

    print("===== ALL PASS =====")
    print("提示：pbxproj 结构与磁盘布局一致。仍建议在装有完整 Xcode 的环境跑一次")
    print("      xcodebuild -project PDFConverter.xcodeproj -scheme PDFConverter build")
    print("      并确认产物 PDFConverter.app/Contents/Resources/ 下有 11 个 *.lproj 目录。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
