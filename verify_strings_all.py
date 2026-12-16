#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全语言本地化文案一致性校验（11 语种）。

与 verify_strings.py（仅覆盖 zh-Hant/ja/ko/ru）的区别：
1. 解析用 macOS 官方 plutil（与应用运行时同一套 .strings 解析器），
   不做手工切片，规避 `v[2:-2]` 这类首字符截断的解析 bug；
2. 覆盖全部 11 个 .lproj，而非固定 4 个。

用法： python3 verify_strings_all.py
退出码 0 表示全部通过。
"""
import json
import os
import re
import subprocess
import sys

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "PDFConverter", "Resources")
SRC = os.path.join(BASE, "zh-Hans.lproj", "Localizable.strings")

# 必须逐字保留的条目
VERBATIM = {
    "ocr.lang.zhHans": "简体中文",
    "ocr.lang.ja": "日本語",
    "type.ai": "AI (DeepSeek)",
    "type.ocr": "OCR",
}

# 源文出现即译文必须保留的品牌/技术 token
TOKENS = [
    "DeepSeek", "LibreOffice", "Microsoft Office", "Apple iWork", "Console.app",
    "Scripts/bundle-tools.sh", "Resources/tools", "pdftotext", "OCR", "PDF", "PNG",
    "Word", "Excel", "PPT", "Markdown", "HTML",
    "https://www.libreoffice.org/download/",
    "PDFConverter.app/Contents/Resources/tools/",
    "com.local.pdfconverter", "deepseek-chat", "Cmd+Enter",
    "API Base URL", "API Key",
]

# 各语言可接受的 "AI" 表述（AI / KI / IA）
AI_FORMS = {"AI", "KI", "IA"}

PH_RE = re.compile(r"\{(\d+)\}")


def plist(path):
    """用 plutil 解析 .strings，返回 {key: value}（保持文件内顺序）。"""
    proc = subprocess.run(
        ["plutil", "-convert", "json", "-o", "-", path],
        capture_output=True, text=True,
    )
    if proc.returncode != 0:
        raise SystemExit(f"解析失败 {path}: {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def check(loc):
    path = os.path.join(BASE, f"{loc}.lproj", "Localizable.strings")
    if not os.path.isfile(path):
        return [f"文件缺失: {loc}.lproj/Localizable.strings"]
    raw = open(path, "rb").read()
    tgt = plist(path)
    problems = []

    # 1) key 集合与顺序
    if list(tgt.keys()) != src_keys:
        missing = [k for k in src_keys if k not in tgt]
        extra = [k for k in tgt if k not in src]
        if missing:
            problems.append(f"缺 key: {missing[:8]}")
        if extra:
            problems.append(f"多 key: {extra[:8]}")
        if not missing and not extra:
            problems.append("key 顺序与源文件不一致")

    # 2) 占位符
    for k in src_keys:
        if k not in tgt:
            continue
        if sorted(PH_RE.findall(src[k])) != sorted(PH_RE.findall(tgt[k])):
            problems.append(f"占位符不一致: {k}")

    # 3) 四条必须逐字保留
    for k, v in VERBATIM.items():
        if tgt.get(k) != v:
            problems.append(f"未逐字保留: {k} = {tgt.get(k)!r} (应为 {v!r})")

    # 4) 结构：换行 / 项目符号 / 箭头数量
    for k in src_keys:
        if k not in tgt:
            continue
        for ch, label in (("\n", "换行"), ("•", "项目符号"), ("→", "箭头")):
            if src[k].count(ch) != tgt[k].count(ch):
                problems.append(f"{label}数量不一致: {k}")

    # 5) 品牌与技术 token
    for k in src_keys:
        if k not in tgt:
            continue
        for tok in TOKENS:
            if tok in src[k] and tok not in tgt[k]:
                problems.append(f"缺 token {tok!r}: {k}")

    # 6) "AI" 表述一致性：源文含 "AI" 时，译文必须使用该语言认可的写法之一
    for k in src_keys:
        if k not in tgt or "AI" not in src[k]:
            continue
        if not any(f in tgt[k] for f in AI_FORMS):
            problems.append(f"未使用本语言的 AI 表述: {k} = {tgt[k]!r}")

    # 7) 编码：无 BOM
    if raw[:3] == b"\xef\xbb\xbf":
        problems.append("含 BOM")

    return problems


src = plist(SRC)
src_keys = list(src.keys())
print(f"源文件 {SRC}\n  keys={len(src_keys)}\n")

ok_all = True
for loc in sorted(d for d in os.listdir(BASE) if d.endswith(".lproj")):
    name = loc[:-len(".lproj")]
    problems = check(name)
    if problems:
        ok_all = False
        print(f"[FAIL] {loc}/Localizable.strings")
        for p in problems:
            print("   -", p)
    else:
        print(f"[PASS] {loc}/Localizable.strings")

print("\n===== ALL PASS =====" if ok_all else "\n===== SOME FAILED =====")
sys.exit(0 if ok_all else 1)
