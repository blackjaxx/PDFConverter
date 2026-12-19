#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验 App 层对 `AppViewModel` 的引用都真实存在。

## 为什么需要它

SwiftUI 视图里写 `viewModel.someProperty`，编译器**只在视图编译时**才检查。
一旦属性被改名，视图文件里的引用会变成「找不到成员」——但这个错误
只有在真正编译 App 层时才会暴露。

而本项目的 App 层是 Xcode 工程（不是 SwiftPM），本地 SwiftPM 测试**编译不到**，
只能靠 CI。当地又恰好存在 Xcode 工具链损坏的情况（本机 `swift-plugin-server`
协议层坏掉，连最小 `@State` 都编不过），于是这类错误只能等 CI 报错才定位得到。

真实发生过一次：把 `needsDeepSeekConfiguration` 改名为 `needsLLMConfiguration`，
改了 ViewModel 却漏改 `ContentView.swift`，CI 报出三行难以定位的错误。

本脚本做纯静态比对：把 `AppViewModel` 暴露的成员列出来，
再把 App 层视图里 `viewModel.xxx` 的引用收集起来，两边取差集。

用法： python3 Scripts/verify_viewmodel_refs.py
退出码 0 = 全部通过。
"""
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
VIEWMODEL = REPO_ROOT / "PDFConverter" / "ViewModels" / "AppViewModel.swift"
APP_DIR = REPO_ROOT / "PDFConverter"


def viewmodel_members() -> set[str]:
    """提取 AppViewModel 暴露的属性名与方法名。"""
    text = VIEWMODEL.read_text("utf-8")
    members: set[str] = set()
    # @Published var xxx / var xxx
    members.update(re.findall(r"@Published\s+(?:private\(set\)\s+)?var\s+([A-Za-z_]\w*)", text))
    members.update(re.findall(r"\bvar\s+([A-Za-z_]\w*)\s*[:{]", text))
    # func xxx(  / func xxx<T>(  （含 static）
    members.update(re.findall(r"\bfunc\s+([A-Za-z_]\w*)\s*(?:<[^>]*>)?\s*\(", text))
    # 计算属性：var xxx: Type { ... } 已在上面覆盖
    return members


def view_references() -> dict[str, set[str]]:
    """收集 App 层视图里 `viewModel.xxx` 的引用。"""
    refs: dict[str, set[str]] = {}
    for path in sorted(APP_DIR.rglob("*.swift")):
        text = path.read_text("utf-8")
        names = set(re.findall(r"\bviewModel\.([A-Za-z_]\w*)", text))
        if names:
            refs[str(path.relative_to(REPO_ROOT))] = names
    return refs


def main() -> int:
    members = viewmodel_members()
    refs = view_references()

    missing: dict[str, set[str]] = {}
    for path, names in refs.items():
        bad = {n for n in names if n not in members}
        if bad:
            missing[path] = bad

    if missing:
        print("✗ 校验失败：")
        for path, names in sorted(missing.items()):
            print(f"   · {path} 引用了 AppViewModel 上不存在的成员：{', '.join(sorted(names))}")
        print("\n   这些多半是「改名时漏改了视图」造成的。")
        print("   改名后请全局搜索旧名字，或先跑本脚本再提交。")
        return 1

    total = sum(len(v) for v in refs.values())
    print(f"✓ App 层对 AppViewModel 的 {total} 处引用全部有效")
    print(f"   AppViewModel 暴露成员 {len(members)} 个，引用文件 {len(refs)} 个")
    for path in sorted(refs):
        print(f"   · {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
