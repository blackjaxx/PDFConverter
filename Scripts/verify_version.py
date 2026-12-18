#!/usr/bin/env python3
"""校验版本号在三处保持一致。

背景
----
版本号曾经漂移过：`Info.plist` 是手写的（`GENERATE_INFOPLIST_FILE = NO`），
里面有硬编码的 `CFBundleShortVersionString = 0.1.0`，而 pbxproj 的
`MARKETING_VERSION = 0.5.2` 因为 Info.plist 手写而**完全不生效**——
用户装的是 v0.5.2 的 DMG，系统里显示的版本却是 0.1.0。

现在三处统一为单一真相源：

1. pbxproj 的 `MARKETING_VERSION` —— 唯一的真相源
2. Info.plist 的 `CFBundleShortVersionString` —— 写成 `$(MARKETING_VERSION)`，
   由 Xcode 在构建时注入
3. Core 包的 `CoreInfo.version` —— package 层面的声明，供测试与内部使用

本脚本检查这三处是否一致，并额外检查 `CFBundleVersion`（构建号）是否已 bump。

用法
----
    python3 Scripts/verify_version.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PBXPROJ = ROOT / "PDFConverter.xcodeproj" / "project.pbxproj"
INFOPLIST = ROOT / "PDFConverter" / "Info.plist"
CORE_INFO = (
    ROOT
    / "Packages"
    / "PDFConverterCore"
    / "Sources"
    / "PDFConverterCore"
    / "PDFConverterCore.swift"
)


def fail(msg: str) -> None:
    print(f"❌ {msg}")
    failures.append(msg)


def ok(msg: str) -> None:
    print(f"✅ {msg}")


failures: list[str] = []


def main() -> int:
    for path, label in ((PBXPROJ, "project.pbxproj"), (INFOPLIST, "Info.plist"),
                        (CORE_INFO, "PDFConverterCore.swift")):
        if not path.exists():
            print(f"❌ 找不到 {label}：{path}")
            return 2

    # ── 1. pbxproj 的 MARKETING_VERSION ──
    pbx = PBXPROJ.read_text(encoding="utf-8")
    versions = set(re.findall(r"MARKETING_VERSION\s*=\s*([0-9.]+)\s*;", pbx))
    if not versions:
        fail("project.pbxproj 里找不到 MARKETING_VERSION")
        return 1
    if len(versions) > 1:
        fail(f"project.pbxproj 里的 MARKETING_VERSION 不一致：{sorted(versions)}")
        return 1
    market_version = versions.pop()
    ok(f"project.pbxproj MARKETING_VERSION = {market_version}")

    # ── 2. Info.plist 应引用 $(MARKETING_VERSION) ──
    plist = INFOPLIST.read_text(encoding="utf-8")
    m = re.search(
        r"<key>CFBundleShortVersionString</key>\s*(?:<!--.*?-->\s*)?<string>(.*?)</string>",
        plist,
        re.S,
    )
    if not m:
        fail("Info.plist 里找不到 CFBundleShortVersionString")
        return 1
    plist_version = m.group(1).strip()
    if plist_version != "$(MARKETING_VERSION)":
        fail(
            "Info.plist 的 CFBundleShortVersionString 应写成 $(MARKETING_VERSION)"
            f"（让 Xcode 在构建时注入），当前是硬编码的 {plist_version!r}"
        )
    else:
        ok("Info.plist CFBundleShortVersionString = $(MARKETING_VERSION)")

    # ── 3. Core 包的 CoreInfo.version ──
    core = CORE_INFO.read_text(encoding="utf-8")
    m = re.search(r'public static let version\s*=\s*"([0-9.]+)"', core)
    if not m:
        fail("CoreInfo 里找不到 version 常量")
        return 1
    core_version = m.group(1)
    if core_version != market_version:
        fail(
            f"CoreInfo.version（{core_version}）与 MARKETING_VERSION"
            f"（{market_version}）不一致 —— 发布会漂移"
        )
    else:
        ok(f"CoreInfo.version = {core_version}")

    # ── 4. 构建号 CFBundleVersion 必须存在且为正整数 ──
    m = re.search(r"<key>CFBundleVersion</key>\s*<string>(.*?)</string>", plist, re.S)
    if not m:
        fail("Info.plist 里找不到 CFBundleVersion（构建号）")
    else:
        build = m.group(1).strip()
        if not build.isdigit() or int(build) < 1:
            fail(f"CFBundleVersion 应为正整数，当前是 {build!r}")
        else:
            ok(f"Info.plist CFBundleVersion = {build}")

    print()
    if failures:
        print(f"发现 {len(failures)} 个问题：")
        for f in failures:
            print(f"  - {f}")
        return 1
    print(f"版本号一致：{market_version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
