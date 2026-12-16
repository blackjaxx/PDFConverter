#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""网页端（门面页）语言包一致性校验 —— lang/*.js，11 语种。

与桌面端脚本 verify_strings.py 的分工：
  · 桌面端 App  → Scripts/verify_strings.py
    （校验 PDFConverter/Resources/*.lproj/Localizable.strings，用 macOS 官方 plutil 解析）
  · 网页端门面页 → Scripts/verify_lang_js.py（本脚本）
    （校验仓库根目录 lang/*.js 静态语言包，用正则解析 window.LANG_XXX = { map: {...} }）

两套资产互不替代，请勿混用。

校验项：
  a. 11 个语言包文件齐全，且与 lang/index.js 里 LANGS 清单的 code 一一对应
     （lang/index.js 是加载器/语言清单，**不是**语言包，必须排除在校验之外）
  b. 各语言包的 key 集合与顺序完全一致（以 lang/zh-CN.js 为基准）
  c. 每个语言包内无重复 key
  d. 无空值（strip 后非空）
  e. 术语检查：
     · 任何语言包里出现独立词 "KI" / "IA" 一律 FAIL（词边界匹配，不误伤单词内部）
     · 基准语言中出现独立词 "AI" 的 key，所有语言包都必须保留 "AI" 原文
       （项目约定：AI 一词在任何语言里都保持英文原文，不本地化成 KI / IA 等）
  f. URL 一致性：各语言包里出现的 https://... URL 集合与基准一致（防止翻译时改坏链接）
  g. 占位符：值里的 {0} {1} 之类花括号占位符集合，与基准对应行一致

用法： python3 Scripts/verify_lang_js.py
退出码 0 表示全部通过，非 0 表示失败。
"""
import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANG_DIR = os.path.join(REPO_ROOT, "lang")
INDEX_JS = os.path.join(LANG_DIR, "index.js")
BASE_CODE = "zh-CN"

# ── 术语约定 ────────────────────────────────────────────────────────────────
# "AI" 是不可翻译的保留词，任何语言都保持英文原文；
# 各语言的本地化异写（德语 KI、西语/葡语/意大利语 IA 等）一律视为违规。
FORBIDDEN_TERMS = ("KI", "IA")

# 独立词匹配：前后不能紧邻英文字母，避免误伤单词内部（如 "EMAIL"、"AIGLE"）
FORBIDDEN_RE = re.compile(
    r"(?<![A-Za-z])(%s)(?![A-Za-z])" % "|".join(FORBIDDEN_TERMS)
)

# 独立词 "AI"（前后不能紧邻英文字母，避免 "AIGLE" 之类误判）
AI_TOKEN_RE = re.compile(r"(?<![A-Za-z])AI(?![A-Za-z])")

# 基准语言中出现独立词 "AI"、因此译文必须保留 "AI" 的 key 的豁免名单。
# privacy.2.p：西语以动词短语起句（"El resumen, la traducción y el Markdown solo envían…"），
# 主语省略后语义仍完整，属正常本地化表达。
AI_EXEMPT_KEYS = frozenset({"privacy.2.p"})

# ── 语法元素 ────────────────────────────────────────────────────────────────
PLACEHOLDER_RE = re.compile(r"\{\d+\}")
URL_RE = re.compile(r"https://[^\s'\"<>()\[\]{}，。；、！？]+")

# lang/index.js 里 LANGS 清单的一行：{ code: 'zh-CN', name: '简体中文', file: 'lang/zh-CN.js', global: 'LANG_ZH_CN' }
INDEX_ENTRY_RE = re.compile(
    r"\{\s*code\s*:\s*'(?P<code>[^']*)'\s*,"
    r"\s*name\s*:\s*'(?P<name>[^']*)'\s*,"
    r"\s*file\s*:\s*'(?P<file>[^']*)'\s*,"
    r"\s*global\s*:\s*'(?P<global>[^']*)'\s*\}"
)
# 兜底：只要 code
INDEX_CODE_RE = re.compile(r"\bcode\s*:\s*'(?P<code>[^']*)'")

# 语言包条目：'key': 'value' 或 "key": "value"，值里允许 \' \" \\ \n 等转义
ENTRY_RE = re.compile(
    r"(?P<kq>['\"])(?P<key>(?:\\.|(?!(?P=kq))[^\\])*)(?P=kq)"
    r"\s*:\s*"
    r"(?P<vq>['\"])(?P<val>(?:\\.|(?!(?P=vq))[^\\])*)(?P=vq)"
)

JS_ESCAPES = {
    "n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f",
    "v": "\v", "0": "\0", "'": "'", '"': '"', "\\": "\\", "/": "/",
}


# ── 解析工具 ────────────────────────────────────────────────────────────────
def strip_comments(text):
    """去掉 JS 注释（// 行注释与 /* */ 块注释），字符串内容原样保留。"""
    out = []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c in "'\"":
            q = c
            out.append(c)
            i += 1
            while i < n:
                if text[i] == "\\" and i + 1 < n:
                    out.append(text[i])
                    out.append(text[i + 1])
                    i += 2
                    continue
                out.append(text[i])
                if text[i] == q:
                    i += 1
                    break
                i += 1
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] != "\n":
                i += 1
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "*":
            j = text.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        out.append(c)
        i += 1
    return "".join(out)


def extract_map_block(text):
    """从 'map: {' 开始，按花括号深度（跳过字符串）截取 map 内容。"""
    m = re.search(r"\bmap\s*:\s*\{", text)
    if not m:
        return None
    start = text.index("{", m.start())
    depth = 0
    i = start
    n = len(text)
    while i < n:
        c = text[i]
        if c in "'\"":
            q = c
            i += 1
            while i < n:
                if text[i] == "\\":
                    i += 2
                    continue
                if text[i] == q:
                    i += 1
                    break
                i += 1
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:i]
        i += 1
    return None


def unescape_js(s):
    """还原 JS 字符串转义：\\n \\t \\' \\\" \\\\ \\uXXXX \\xNN 等。"""
    out = []
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c != "\\" or i + 1 >= n:
            out.append(c)
            i += 1
            continue
        e = s[i + 1]
        if e == "u":
            hex4 = s[i + 2:i + 6]
            if len(hex4) == 4 and re.fullmatch(r"[0-9a-fA-F]{4}", hex4):
                out.append(chr(int(hex4, 16)))
                i += 6
                continue
        elif e == "x":
            hex2 = s[i + 2:i + 4]
            if len(hex2) == 2 and re.fullmatch(r"[0-9a-fA-F]{2}", hex2):
                out.append(chr(int(hex2, 16)))
                i += 4
                continue
        out.append(JS_ESCAPES.get(e, e))
        i += 2
    return "".join(out)


def parse_pack(path):
    """解析语言包，返回 (entries, declared_code, error)。

    entries: [(key, value), ...]，保持文件内出现顺序（含重复项，便于查重）
    """
    raw = open(path, "rb").read()
    if raw[:3] == b"\xef\xbb\xbf":
        return [], None, "含 BOM"
    text = raw.decode("utf-8")
    clean = strip_comments(text)

    code_m = re.search(r"\bcode\s*:\s*'([^']*)'", clean) or \
        re.search(r'\bcode\s*:\s*"([^"]*)"', clean)
    declared = code_m.group(1) if code_m else None

    block = extract_map_block(clean)
    if block is None:
        return None, declared, "找不到 map: { ... } 块"

    entries = []
    for m in ENTRY_RE.finditer(block):
        key = unescape_js(m.group("key"))
        val = unescape_js(m.group("val"))
        entries.append((key, val))
    if not entries:
        return None, declared, "map: { ... } 里没解析到任何 key/value"
    return entries, declared, None


def parse_index_langs(path):
    """从 lang/index.js 里解析 LANGS 清单，返回 [code, ...]。"""
    text = open(path, "rb").read().decode("utf-8")
    clean = strip_comments(text)
    codes = []
    for m in INDEX_ENTRY_RE.finditer(clean):
        code = m.group("code").strip()
        if code:
            codes.append(code)
    if not codes:
        for m in INDEX_CODE_RE.finditer(clean):
            code = m.group("code").strip()
            if code:
                codes.append(code)
    return codes


def urls_of(value):
    """取出一条文案里的所有 https:// 链接（去掉句末标点）。"""
    found = set()
    for u in URL_RE.findall(value):
        u = u.rstrip(".,;:!?、。，；：！？")
        if u:
            found.add(u)
    return found


def placeholders_of(value):
    return sorted(PLACEHOLDER_RE.findall(value))


# ── 校验 ────────────────────────────────────────────────────────────────────
def check_pack(code, entries, declared, base_map, base_urls, ai_keys):
    """校验单个语言包，返回问题列表。"""
    problems = []

    # 0) 语言包自报的 code 必须与文件名一致
    if declared != code:
        problems.append(f"包内 code 与文件名不一致: {declared!r} (应为 {code!r})")

    # 1) 重复 key
    seen = set()
    dupes = []
    for k, _ in entries:
        if k in seen and k not in dupes:
            dupes.append(k)
        seen.add(k)
    for k in dupes:
        problems.append(f"重复 key: {k}")

    # 2) key 集合与顺序（以基准语言包为准）
    keys = [k for k, _ in entries]
    base_keys = list(base_map.keys())
    if keys != base_keys:
        missing = [k for k in base_keys if k not in seen]
        extra = [k for k in seen if k not in base_map]
        for k in missing:
            problems.append(f"缺 key: {k}")
        for k in extra:
            problems.append(f"多 key: {k}")
        if not missing and not extra:
            problems.append("key 顺序与基准不一致")

    # 3) 空值
    for k, v in entries:
        if not v.strip():
            problems.append(f"空值: {k}")

    # 4) 术语：禁止 KI / IA；AI 相关 key 必须保留 "AI"
    for k, v in entries:
        m = FORBIDDEN_RE.search(v)
        if m:
            problems.append(
                f"术语违规（应为 AI，实际出现 {m.group(1)!r}）: {k} = {v!r}"
            )
    for k in ai_keys:
        if k in AI_EXEMPT_KEYS or k not in seen:
            continue
        v = dict(entries).get(k, "")
        if not AI_TOKEN_RE.search(v):
            problems.append(f"AI 术语缺失: {k} = {v!r}")

    # 5) URL 集合与基准一致
    own_urls = set()
    for _, v in entries:
        own_urls |= urls_of(v)
    if own_urls != base_urls:
        for u in sorted(base_urls - own_urls):
            problems.append(f"缺 URL: {u}")
        for u in sorted(own_urls - base_urls):
            problems.append(f"多 URL: {u}")

    # 6) 占位符与基准对应行一致
    own_map = dict(entries)
    for k, base_v in base_map.items():
        if k not in own_map:
            continue
        if placeholders_of(own_map[k]) != placeholders_of(base_v):
            problems.append(
                f"占位符不一致: {k}（基准 {placeholders_of(base_v)}，"
                f"实际 {placeholders_of(own_map[k])}）"
            )

    return problems


def main():
    if not os.path.isfile(INDEX_JS):
        print(f"找不到语言清单: {INDEX_JS}", file=sys.stderr)
        return 2

    codes = parse_index_langs(INDEX_JS)
    if not codes:
        print(f"语言清单里没解析到任何语言: {INDEX_JS}", file=sys.stderr)
        return 2

    # a) 文件齐全
    packs = []          # [(code, path, entries, declared, error)]
    global_problems = []
    for code in codes:
        path = os.path.join(LANG_DIR, f"{code}.js")
        if not os.path.isfile(path):
            global_problems.append(f"文件缺失: lang/{code}.js")
            packs.append((code, path, None, None, "文件缺失"))
            continue
        entries, declared, err = parse_pack(path)
        packs.append((code, path, entries, declared, err))

    # lang/ 下不得有多余语言包文件（index.js 是加载器，不参与校验）
    expected = {f"{c}.js" for c in codes}
    for name in sorted(os.listdir(LANG_DIR)):
        if not name.endswith(".js") or name == "index.js":
            continue
        if name not in expected:
            global_problems.append(f"多余语言包文件: lang/{name}（不在 index.js 的 LANGS 清单里）")

    # 基准语言包
    base_code = BASE_CODE if BASE_CODE in codes else codes[0]
    base_pack = next((p for p in packs if p[0] == base_code), None)
    if base_pack is None or base_pack[2] is None:
        print(f"基准语言包缺失或无法解析: lang/{base_code}.js", file=sys.stderr)
        return 2

    base_entries = base_pack[2]
    base_map = {}
    for k, v in base_entries:
        base_map.setdefault(k, v)
    base_urls = set()
    for v in base_map.values():
        base_urls |= urls_of(v)
    ai_keys = [k for k, v in base_map.items() if AI_TOKEN_RE.search(v)]

    print(f"语言清单 {INDEX_JS}（{len(codes)} 个语言包）")
    print(f"基准语言包 lang/{base_code}.js  keys={len(base_map)}\n")

    ok_all = True
    for code, path, entries, declared, err in packs:
        rel = os.path.relpath(path, REPO_ROOT)
        if entries is None:
            ok_all = False
            print(f"[FAIL] {rel}")
            print("   -", err)
            continue
        problems = check_pack(code, entries, declared, base_map, base_urls, ai_keys)
        if problems:
            ok_all = False
            print(f"[FAIL] {rel}")
            for p in problems:
                print("   -", p)
        else:
            print(f"[PASS] {rel}")

    if global_problems:
        ok_all = False
        print("\n[FAIL] lang/ 目录")
        for p in global_problems:
            print("   -", p)

    print("\n===== ALL PASS =====" if ok_all else "\n===== SOME FAILED =====")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
