#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""网页端（门面页）语言包一致性校验 —— 仓库根目录 lang/*.js，11 语种。

与桌面端脚本 verify_strings.py 的分工：
  · 桌面端 App   → Scripts/verify_strings.py
    （校验 PDFConverter/Resources/*.lproj/Localizable.strings，用 macOS 官方 plutil 解析）
  · 网页端门面页 → Scripts/verify_lang_js.py（本脚本）
    （校验仓库根目录 lang/*.js 静态语言包，用正则解析 window.LANG_XXX = { map: {...} }）

两套资产互不替代，请勿混用。
lang/index.js 是加载器与语言清单，**不是**语言包，必须排除在校验之外。

校验项：
  a. 11 个语言包文件齐全，且与 lang/index.js 里 LANGS 清单的 code 一一对应
  b. 各语言包的 key 集合与顺序完全一致（以 lang/zh-CN.js 为基准）
  c. 每个语言包内无重复 key
  d. 无空值（strip 后非空）
  e. 术语检查：
     · 任何语言包里出现独立词 "KI" / "IA" 一律 FAIL（词边界匹配，不误伤单词内部）
     · 规则 A（AI 主语一致性）：基准 value 里含 "AI" 的 key，译文 value 必须也含 "AI"
       （子串匹配，大小写敏感；项目约定：AI 一词在任何语言里都保持英文原文）
     · 规则 B（同 section 术语一致性）：section 按 key 前两段划分（privacy.2 / table.r12 /
       form.desktop …）。若某个 section 的**基准整组**都含该术语，则该 section 所有 key
       的译文都必须含它——抓 es 那种「同段自相矛盾」（privacy.2.h4 有 AI 主语、
       privacy.2.p 整句却没有）。
       注意：基准里混用术语的 section（table.r12 只有 c1='AI'、form.desktop 只有 b1 含 AI）
       退化为规则 A 逐 key 判定，否则会把「摘要 / 翻译 / Markdown」这类合法文案误判成缺 AI。
     · 技术/品牌 token 逐字保留（见 TOKENS）
     · 少数 token 用变体集（见 TOKEN_VARIANTS）
  f. URL 一致性：各语言包里出现的 https://... URL 集合与基准一致（防止翻译时改坏链接）
  g. 占位符：值里的 {0} {1} 之类花括号占位符集合，与基准对应行一致
  h. 箭头 "→" 数量：译文与基准完全一致（双向，基准 0 则译文也必须 0）
  i. 关键数字：基准里 ≥10 的数字（23 / 13 / 256 等）译文必须保留，
     另抽查 quickstart 的 1. / 2. 序号
  j. 中文残留：非 zh 简体/繁体包不得残留 zh-CN 源串
     （判定依据是"命中 zh-CN 源串"，而不是"出现汉字"——日语合法含汉字）
  k. README 术语与镜像检查（仓库根目录 12 个 README*.md）：
     · 正文（不含反引号代码片段与围栏代码块）出现独立词 "KI" / "IA" → FAIL
     · 每个 README 都必须写明校验命令与 docs/TERMINOLOGY.md 术语基线链接 → 缺则 FAIL
     （README 的多语言版本同样受术语基线约束：AI 不得写成 KI / IA）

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

# "AI" 术语（子串匹配，大小写敏感）：基准含 AI → 译文必须含 AI
AI_TERM = "AI"

# 技术/品牌 token：基准里出现，译文必须逐字出现（大小写敏感）。
TOKENS = [
    "Poppler", "pdftoppm", "pdftotext", "qpdf", "Ghostscript", "Tesseract",
    "PDFKit", "WebKit", "WKWebView", "DeepSeek Chat API", "Microsoft Office",
    "Apple iWork", "LibreOffice", "SwiftUI", "Swift", "FastAPI", "Docker",
    "macOS", "MIT", "PNG", "JPEG", "TIFF", "PDF", "Word", "Excel", "PPT",
    "Markdown", "HTML", "OCR", "PWA", "SSE", "CLI", "DMG", "AES", "256-bit",
    "App Store",
]

# 少数 token 各语言写法不同，硬性逐字会误报 → 用变体集（大小写不敏感，命中其一即可）。
# "Web" 的俄语用 "веб-" 前缀（веб-версия），因此单列。
TOKEN_VARIANTS = {
    "API Key": ["API Key", "API-Key", "API-ключ", "clave de API", "clé d’API",
                "clé d'API", "API"],
    "App Bundle": ["App Bundle", "App-Bundle", "bundle de l’application",
                   "bundle dell’app", "bundle de l'application", "bundle dell'app"],
    "Web": ["web", "веб"],
}

# ── 语法元素 ────────────────────────────────────────────────────────────────
PLACEHOLDER_RE = re.compile(r"\{\d+\}")
URL_RE = re.compile(r"https://[^\s'\"<>()\[\]{}，。；、！？]+")
ARROW = "→"
NUM_RE = re.compile(r"\d+")
HAN_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")

# 基准里 ≥ 该值的数字必须原样保留（23 / 13 / 256 之类）
NUM_KEEP_MIN = 10
# 列表序号抽查：key → 必须出现的数字
NUMBER_KEYS = {
    "quickstart.desktop.cm1": ["1"],
    "quickstart.desktop.cm2": ["2"],
}
# 不做中文残留检查的语言包（简繁中文本就同源）
CJK_EXEMPT_CODES = {"zh-CN", "zh-TW"}

# lang/index.js 里 LANGS 清单的一行：
# { code: 'zh-CN', name: '简体中文', file: 'lang/zh-CN.js', global: 'LANG_ZH_CN',
#   readme: { file: 'README.md', matrix: '功能矩阵' } }
# readme 是可选项（用于把门面页的文档链接指向各语言自己的 README）
INDEX_ENTRY_RE = re.compile(
    r"\{\s*code\s*:\s*'(?P<code>[^']*)'\s*,"
    r"\s*name\s*:\s*'(?P<name>[^']*)'\s*,"
    r"\s*file\s*:\s*'(?P<file>[^']*)'\s*,"
    r"\s*global\s*:\s*'(?P<global>[^']*)'"
    r"(?:\s*,\s*readme\s*:\s*\{[^}]*\})?\s*\}"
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
        return None, None, "含 BOM"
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


def numbers_of(value):
    return sorted(NUM_RE.findall(value))


def has_variant(value, variants):
    """变体集命中（大小写不敏感）。"""
    low = value.lower()
    return any(v.lower() in low for v in variants)


def section_of(key):
    """section 划分：按 key 的 "." 前两段（privacy.2 / table.r12 / form.desktop …）。"""
    return ".".join(key.split(".")[:2])


def uniform_term_sections(base_map, term):
    """找出「基准整组都含该术语」的 section → {section: [key, ...]}。

    基准混用术语的 section 不在其中（那种组退化为逐 key 判定，避免误报）。
    """
    groups = {}
    for k in base_map:
        groups.setdefault(section_of(k), []).append(k)
    out = {}
    for sec, ks in groups.items():
        if all(term in base_map[k] for k in ks):
            out[sec] = ks
    return out


# ── README 检查 ────────────────────────────────────────────────────────────
README_REQUIRED = (
    "python3 Scripts/verify_lang_js.py",   # 校验命令（多语言版本不得漏写）
    "docs/TERMINOLOGY.md",                  # 术语基线链接
)


def strip_code_spans(text):
    """去掉围栏代码块与行内代码，只留正文（保留换行，行号不漂移）。

    README 里"禁止 `KI` / `IA` 异写"这类**反例引用**在反引号内，不能算违规。
    """
    def blank(m):
        return re.sub(r"[^\n]", " ", m.group(0))

    text = re.sub(r"```.*?```", blank, text, flags=re.S)   # 围栏代码块
    text = re.sub(r"`[^`]*`", blank, text)                  # 行内代码
    return text


def check_readme(path):
    """校验单个 README：术语异写 + 多语言镜像完整性。"""
    problems = []
    text = open(path, "rb").read().decode("utf-8")
    body = strip_code_spans(text)

    for m in FORBIDDEN_RE.finditer(body):
        line_no = body[:m.start()].count("\n") + 1
        problems.append(
            f"术语违规（应为 AI，实际出现 {m.group(1)!r}）: 第 {line_no} 行"
        )

    for need in README_REQUIRED:
        if need not in text:
            problems.append(f"缺少必需内容: {need!r}")

    return problems


# ── 校验 ────────────────────────────────────────────────────────────────────
def check_pack(code, entries, declared, base_map, base_urls, ai_keys,
              ai_sections, cjk_blacklist):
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

    own_map = dict(entries)

    # 3) 空值
    for k, v in entries:
        if not v.strip():
            problems.append(f"空值: {k}")

    # 4) 术语：禁止 KI / IA；规则 A（AI 主语）+ 规则 B（同 section 术语一致）
    for k, v in entries:
        m = FORBIDDEN_RE.search(v)
        if m:
            problems.append(
                f"术语违规（应为 AI，实际出现 {m.group(1)!r}）: {k} = {v!r}"
            )
    # 规则 B 覆盖 section 内所有 key；规则 A 覆盖其余基准含 AI 的 key
    term_required = {}
    for sec, ks in ai_sections.items():
        for k in ks:
            term_required[k] = f"同 section 术语不一致（{sec}）"
    for k in ai_keys:
        term_required.setdefault(k, "AI 术语缺失")
    for k, label in term_required.items():
        if k not in own_map:
            continue
        if AI_TERM not in own_map[k]:
            problems.append(f"{label}: {k} = {own_map[k]!r}")

    # 5) 技术/品牌 token 逐字保留 + 变体集
    for k, base_v in base_map.items():
        if k not in own_map:
            continue
        tgt = own_map[k]
        for tok in TOKENS:
            if tok not in base_v:
                continue
            if tok not in tgt:
                problems.append(f"缺 token {tok!r}: {k} = {tgt!r}")
        for tok, variants in TOKEN_VARIANTS.items():
            if tok not in base_v:
                continue
            if not has_variant(tgt, variants):
                problems.append(
                    f"token {tok!r} 表述不一致: {k} = {tgt!r}（允许: {variants}）"
                )

    # 6) URL 集合与基准一致
    own_urls = set()
    for _, v in entries:
        own_urls |= urls_of(v)
    if own_urls != base_urls:
        for u in sorted(base_urls - own_urls):
            problems.append(f"缺 URL: {u}")
        for u in sorted(own_urls - base_urls):
            problems.append(f"多 URL: {u}")

    # 7) 占位符与基准对应行一致
    for k, base_v in base_map.items():
        if k not in own_map:
            continue
        if placeholders_of(own_map[k]) != placeholders_of(base_v):
            problems.append(
                f"占位符不一致: {k}（基准 {placeholders_of(base_v)}，"
                f"实际 {placeholders_of(own_map[k])}）"
            )

    # 8) 箭头数量（双向：译文箭头数必须与基准完全一致；基准 0 则译文也必须 0，
    #    否则 "A / B"（并列）会被悄悄改成 "A → B"（流水线先后），语义就变了）
    for k, base_v in base_map.items():
        if k not in own_map:
            continue
        n = base_v.count(ARROW)
        m = own_map[k].count(ARROW)
        if m != n:
            problems.append(f"箭头数量不一致: {k}（基准 {n}，实际 {m}）")

    # 9) 关键数字
    for k, base_v in base_map.items():
        if k not in own_map:
            continue
        tgt = own_map[k]
        for num in NUM_RE.findall(base_v):
            if len(num) >= 2 and int(num) >= NUM_KEEP_MIN and num not in tgt:
                problems.append(f"缺数字 {num!r}: {k} = {tgt!r}")
    for k, nums in NUMBER_KEYS.items():
        if k not in own_map:
            continue
        for num in nums:
            if num not in own_map[k]:
                problems.append(f"缺序号 {num!r}: {k} = {own_map[k]!r}")

    # 10) 中文残留（命中 zh-CN 源串才算残留；日语合法含汉字）
    if code not in CJK_EXEMPT_CODES:
        for k, v in entries:
            hit = next((b for b in cjk_blacklist if b in v), None)
            if hit is not None:
                problems.append(f"中文残留（命中 zh-CN 源串 {hit!r}）: {k} = {v!r}")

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
            global_problems.append(
                f"多余语言包文件: lang/{name}（不在 index.js 的 LANGS 清单里）")

    # 基准语言包
    base_code = BASE_CODE if BASE_CODE in codes else codes[0]
    base_pack = next((p for p in packs if p[0] == base_code), None)
    if base_pack is None or base_pack[2] is None:
        print(f"基准语言包缺失或无法解析: lang/{base_code}.js", file=sys.stderr)
        return 2

    base_map = {}
    for k, v in base_pack[2]:
        base_map.setdefault(k, v)
    base_urls = set()
    for v in base_map.values():
        base_urls |= urls_of(v)
    ai_keys = [k for k, v in base_map.items() if AI_TERM in v]
    ai_sections = uniform_term_sections(base_map, AI_TERM)
    cjk_blacklist = [v for v in base_map.values() if HAN_RE.search(v)]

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
        problems = check_pack(code, entries, declared, base_map, base_urls,
                              ai_keys, ai_sections, cjk_blacklist)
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

    # k) README 术语与多语言镜像检查
    readmes = sorted(f for f in os.listdir(REPO_ROOT)
                     if f.startswith("README") and f.endswith(".md"))
    if readmes:
        print(f"\nREADME 术语与镜像检查（{len(readmes)} 个 README）")
    for name in readmes:
        path = os.path.join(REPO_ROOT, name)
        problems = check_readme(path)
        if problems:
            ok_all = False
            print(f"[FAIL] {name}")
            for p in problems:
                print("   -", p)
        else:
            print(f"[PASS] {name}")

    print("\n===== ALL PASS =====" if ok_all else "\n===== SOME FAILED =====")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
