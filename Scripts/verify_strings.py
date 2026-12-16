#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全语言本地化文案一致性校验（11 语种）—— 桌面端 App 专用。

本脚本只校验桌面端的 .strings 资源（PDFConverter/Resources/*.lproj/），
网页端门面页的静态语言包（仓库根目录 lang/*.js）是另一套资产，
请改用 Scripts/verify_lang_js.py 校验（它会排除 lang/index.js 这个加载器文件）。
两套资产各用各的脚本，互不替代。

与早期 verify_strings.py（仅覆盖 zh-Hant/ja/ko/ru）的区别：
1. 解析用 macOS 官方 plutil（与应用运行时同一套 .strings 解析器），
   不做手工切片，规避 `v[2:-2]` 这类首字符截断的解析 bug；
2. 覆盖全部 11 个 .lproj，而非固定 4 个。

用法： python3 Scripts/verify_strings.py
退出码 0 表示全部通过。
"""
import json
import os
import re
import subprocess
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(REPO_ROOT, "PDFConverter", "Resources")
SRC = os.path.join(BASE, "zh-Hans.lproj", "Localizable.strings")

# 必须逐字保留的条目
VERBATIM = {
    "ocr.lang.zhHans": "简体中文",
    "ocr.lang.ja": "日本語",
    "type.ai": "AI (DeepSeek)",
    "type.ocr": "OCR",
}

# 源文出现即译文必须保留的品牌/技术 token。
# 值为该 token 在各语言中可接受的表述集合（1 个 = 必须逐字一致；
# 多个 = 该语言习惯的等价写法，例如各语言键盘上回车键的官方叫法）。
TOKENS = [
    ("DeepSeek", ["DeepSeek"]),
    ("LibreOffice", ["LibreOffice"]),
    ("Microsoft Office", ["Microsoft Office"]),
    ("Apple iWork", ["Apple iWork"]),
    ("Console.app", ["Console.app"]),
    ("Scripts/bundle-tools.sh", ["Scripts/bundle-tools.sh"]),
    ("Resources/tools", ["Resources/tools"]),
    ("pdftotext", ["pdftotext"]),
    ("OCR", ["OCR"]),
    ("PDF", ["PDF"]),
    ("PNG", ["PNG"]),
    ("Word", ["Word"]),
    ("Excel", ["Excel"]),
    ("PPT", ["PPT"]),
    ("Markdown", ["Markdown"]),
    ("HTML", ["HTML"]),
    ("https://www.libreoffice.org/download/", ["https://www.libreoffice.org/download/"]),
    ("PDFConverter.app/Contents/Resources/tools/",
     ["PDFConverter.app/Contents/Resources/tools/"]),
    ("com.local.pdfconverter", ["com.local.pdfconverter"]),
    ("deepseek-chat", ["deepseek-chat"]),
    ("API Base URL", ["API Base URL"]),
    # 快捷键：Cmd 修饰键不变，回车键按该语言键盘官方名称（Apple HIG 惯例）
    ("Cmd+Enter", ["Cmd+Enter", "Cmd+Return", "Cmd+Intro", "Cmd+Entrée",
                   "Cmd+Eingabe", "Cmd+Invio", "⌘+Enter", "⌘+Return",
                   "⌘+Intro", "⌘+Entrée"]),
    # "API Key"：字段名 label.apiKey 保持原样，叙述性文案可用本地化说法
    ("API Key", ["API Key", "API-Schlüssel", "API-Schluessel",
                 "clave de API", "clé API", "clé d'API", "clé d’API"]),
]

# "AI" 是不可翻译的保留词：type.ai 必须逐字为 "AI (DeepSeek)"，
# 其余文案也统一使用 "AI"（不引入 KI / IA 等各语言异写，避免同一界面表述不一致）。
AI_FORMS = {"AI"}

PH_RE = re.compile(r"\{(\d+)\}")


def section_of(key):
    """术语 section：按 key 的 "." 前两段划分（type.ai / privacy.2 / settings.aiKeyHint …）。"""
    return ".".join(key.split(".")[:2])


def uniform_term_sections(mapping, term):
    """找出「源文整组都含该术语」的 section → {section: [key, ...]}。

    源文混用术语的 section 不在其中（那种组退化为逐 key 判定，避免误报）。
    """
    groups = {}
    for k in mapping:
        groups.setdefault(section_of(k), []).append(k)
    return {sec: ks for sec, ks in groups.items()
            if all(term in mapping[k] for k in ks)}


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
        for tok, variants in TOKENS:
            if tok in src[k] and not any(v in tgt[k] for v in variants):
                problems.append(f"缺 token {tok!r}: {k} = {tgt[k]!r}")

    # 6) "AI" 表述一致性（规则 A）：源文含 "AI" 时，译文必须使用该语言认可的写法之一
    for k in src_keys:
        if k not in tgt or "AI" not in src[k]:
            continue
        if not any(f in tgt[k] for f in AI_FORMS):
            problems.append(f"未使用本语言的 AI 表述: {k} = {tgt[k]!r}")

    # 6b) 同 section 术语一致性（规则 B）：源文整组含 "AI" 的 section，译文组内必须都含，
    #     抓「同段自相矛盾」（同 section 里有的文案有 AI 主语、有的整句没有）
    for sec, ks in AI_SECTIONS.items():
        for k in ks:
            if k not in tgt:
                continue
            if not any(f in tgt[k] for f in AI_FORMS):
                problems.append(f"同 section 术语不一致（{sec}）: {k} = {tgt[k]!r}")

    # 7) 编码：无 BOM
    if raw[:3] == b"\xef\xbb\xbf":
        problems.append("含 BOM")

    return problems


src = plist(SRC)
src_keys = list(src.keys())
AI_SECTIONS = uniform_term_sections(src, "AI")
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
