#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验 App 层的每个 Swift 文件都已登记进 Xcode 项目。

## 为什么需要它

桌面端是 Xcode 工程（不是 SwiftPM），**新增一个 `.swift` 文件不会自动参与编译**——
必须手工在 `project.pbxproj` 里登记四处：

1. `PBXBuildFile` —— 构建条目
2. `PBXFileReference` —— 文件引用
3. `PBXGroup` —— 归到某个目录组
4. `PBXSourcesBuildPhase` —— 进编译源列表

漏了任何一处，症状都是「`XXXView` is not in scope」这类**看起来毫不相关**的编译错误，
而且只有 Xcode / CI 能发现——本机若 SwiftUI 工具链损坏就完全无从察觉。

这个疏漏在开发过程中真实出现过两次（`PDFPreviewView.swift` 没登记、
`LLMSettings.swift` 没登记），每次都要等 CI 报出「cannot find X in scope」才定位得到。

因此把规则做成静态校验：比对磁盘上的 Swift 文件与 pbxproj 里的引用。

用法： python3 Scripts/verify_pbxproj_sources.py
退出码 0 = 全部通过。
"""
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
APP_DIR = REPO_ROOT / "PDFConverter"
PBXPROJ = REPO_ROOT / "PDFConverter.xcodeproj" / "project.pbxproj"

# 这些目录不参与 App target 的编译
SKIP_DIRS = {".build", "build", "DerivedData", ".venv"}


def disk_swift_files() -> set[str]:
    """App 目录下所有 Swift 文件的文件名。"""
    names = set()
    for path in APP_DIR.rglob("*.swift"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        names.add(path.name)
    return names


def pbxproj_swift_files() -> set[str]:
    """pbxproj 里登记的 Swift 文件名。"""
    text = PBXPROJ.read_text("utf-8")
    # 只看 PBXFileReference 段，且必须是 sourcecode.swift
    refs = re.findall(
        r"isa = PBXFileReference;[^}]*?lastKnownFileType = sourcecode\.swift;\s*"
        r"path = ([^;]+);",
        text,
    )
    return {Path(p).name for p in refs}


def main() -> int:
    disk = disk_swift_files()
    pbx = pbxproj_swift_files()

    missing = sorted(disk - pbx)
    extra = sorted(pbx - disk)

    if missing or extra:
        print("✗ 校验失败：")
        for name in missing:
            print(f"   · {name} 在磁盘上，但没登记进 project.pbxproj —— 它不会参与编译")
        for name in extra:
            print(f"   · {name} 在 project.pbxproj 里，但磁盘上不存在")
        print("\n   新增 Swift 文件后，请在 project.pbxproj 里登记四处：")
        print("     PBXBuildFile / PBXFileReference / PBXGroup / PBXSourcesBuildPhase")
        return 1

    print(f"✓ App 层全部 {len(disk)} 个 Swift 文件都已登记进 Xcode 项目")
    for name in sorted(disk):
        print(f"   · {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
