#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验源码里没有引用「尚未发布」的版本号。

背景
----
全仓曾出现 81 处 `v0.6.2` / `v0.6.3` 的注释，而实际只发布到 v0.6.1。
读者看到「v0.6.3 新增」会困惑：到底是哪个 v0.6.3？哪天发布的？
版本号是会变的，语义不会——所以正确写法是描述**功能**（「资源回收：任务 TTL + 磁盘配额」），
而不是描述**版本**。

本脚本按「当前发布版本」动态判定，而不是硬编码某个版本号：
- 从 `project.pbxproj` 的 `MARKETING_VERSION` 读出当前发布版本（单一真相源）
- 全仓扫描 `vX.Y.Z` 形式的版本引用
- 凡 **高于** 当前发布版本的引用 → 报错（这些版本还不存在）
- 低于或等于当前发布版本的引用 → 放行（历史版本引用是合法的）
- 将来 bump 到 v0.6.2 后，`v0.6.2` 自动变成合法引用，无需改脚本

豁免：CHANGELOG.md 与 docs/RELEASING.md —— 这两处本就该记录版本历史。

用法
----
    python3 Scripts/verify_no_stale_versions.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PBXPROJ = ROOT / "PDFConverter.xcodeproj" / "project.pbxproj"

# 只扫这些后缀的源码与文档
EXTS = {".swift", ".py", ".js", ".html", ".md", ".yml", ".yaml", ".sh", ".css"}
# 本就该记录版本历史的文件，以及本脚本自身（它必须举例说明违规形态）
EXEMPT = {"CHANGELOG.md", "docs/RELEASING.md",
          "Scripts/verify_no_stale_versions.py"}

# 必须只有**一个**捕获组：多组会让 group(1) 只拿到主版本号那一段
VERSION_RE = re.compile(r"\bv(\d+\.\d+\.\d+)\b")

# 各后缀的注释前缀。**只扫注释**是刻意的：我们要治的是「注释里写版本号」，
# 而代码里的版本号常指第三方工具（如 sync-github.sh 里的 gh CLI v2.92.0），
# 那类引用是合法的，不该误报。
COMMENT_PREFIX = {
    ".swift": ("//", "/*", "*", "///"),
    ".js": ("//", "/*", "*"),
    ".css": ("//", "/*", "*"),
    ".html": ("//", "/*", "*", "<!--"),
    ".py": ("#",),
    ".yml": ("#",),
    ".yaml": ("#",),
    ".sh": ("#",),
}


def parse_version(text: str) -> tuple[int, int, int]:
    parts = text.strip().split(".")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        raise ValueError(f"无法解析版本号：{text!r}")
    return tuple(int(p) for p in parts)  # type: ignore[return-value]


def current_release_version() -> tuple[int, int, int]:
    pbx = PBXPROJ.read_text(encoding="utf-8")
    versions = set(re.findall(r"MARKETING_VERSION\s*=\s*([0-9.]+)\s*;", pbx))
    if len(versions) != 1:
        raise ValueError(
            f"project.pbxproj 里的 MARKETING_VERSION 不唯一或缺失：{sorted(versions)}"
        )
    return parse_version(versions.pop())


def source_files() -> list[Path]:
    """遍历工作区收集待扫描文件。

    **刻意不用 `git ls-files`**：那样会漏掉尚未提交的新文件——
    而「新建文件时顺手写了句 v0.6.3」恰恰是最容易发生的场景。
    改为直接遍历目录树，跳过依赖与构建产物。
    """
    skip_dirs = {
        ".git", ".venv", "venv", "node_modules", ".build", ".ruff_cache",
        "DerivedData", "__pycache__", ".pytest_cache", "data", "outputs",
    }
    found: list[Path] = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix not in EXTS:
            continue
        if any(part in skip_dirs for part in path.relative_to(ROOT).parts):
            continue
        found.append(path)
    return sorted(found)


def comment_lines(text: str, suffix: str) -> list[tuple[int, str]]:
    """只返回注释行（Markdown 视为全文皆正文）。"""
    lines = text.splitlines()
    if suffix == ".md":
        return list(enumerate(lines, start=1))
    prefixes = COMMENT_PREFIX.get(suffix, ())
    out: list[tuple[int, str]] = []
    for lineno, line in enumerate(lines, start=1):
        stripped = line.lstrip()
        if any(stripped.startswith(p) for p in prefixes):
            out.append((lineno, line))
    return out


def main() -> int:
    try:
        current = current_release_version()
    except Exception as exc:
        print(f"❌ 读取当前发布版本失败：{exc}")
        return 2

    current_text = ".".join(str(p) for p in current)
    print(f"✅ 当前发布版本：v{current_text}")

    offenders: list[str] = []
    scanned = 0
    for path in source_files():
        rel = str(path.relative_to(ROOT))
        if rel in EXEMPT:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        scanned += 1
        for lineno, line in comment_lines(text, path.suffix):
            for match in VERSION_RE.finditer(line):
                try:
                    found = parse_version(match.group(1))
                except ValueError:
                    continue
                if found > current:
                    offenders.append(
                        f"{rel}:{lineno}  v{match.group(1)}  "
                        f"{line.strip()[:90]}"
                    )

    if offenders:
        print(f"\n❌ 发现 {len(offenders)} 处引用了尚未发布的版本号"
              f"（当前发布版本为 v{current_text}）：\n")
        for item in offenders:
            print(f"  · {item}")
        print("\n  修法：把注释里的版本号改成功能描述，例如")
        print("    「v0.6.3 新增：资源回收」→「资源回收：任务 TTL + 磁盘配额」")
        print("  版本号是会变的，语义不会；豁免文件："
              f"{'、'.join(sorted(EXEMPT))}")
        return 1

    print(f"✅ 源码中无未发布版本号引用（已扫描 {scanned} 个文件）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
