#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""仅覆盖 zh-Hant / ja / ko / ru 四个亚洲语言包的文案一致性校验。

全 11 语种校验请用 Scripts/verify_strings.py（基于 macOS 官方 plutil 解析）。

用法： python3 verify_strings.py
退出码 0 表示全部通过。
"""
import re, sys, os

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(REPO_ROOT, "PDFConverter", "Resources")
SRC = os.path.join(BASE, "zh-Hans.lproj", "Localizable.strings")
TARGETS = ["zh-Hant", "ja", "ko", "ru"]

LINE_RE = re.compile(r'^"[^"]+" = ".*";$')

def parse(path):
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    entries = []      # (key, value)
    bad_lines = []
    for i, line in enumerate(raw.split("\n"), 1):
        if line.strip() == "":
            continue
        if line.lstrip().startswith("/*"):
            continue
        if not LINE_RE.match(line):
            bad_lines.append((i, line))
            continue
        k, v = line.split(" = ", 1)
        k = k[1:-1]
        v = v[1:-2]  # strip leading '"' and trailing '";'
        entries.append((k, v))
    return raw, entries, bad_lines

def ph(v):
    return sorted(re.findall(r'\{(\d+)\}', v))

src_raw, src, src_bad = parse(SRC)
src_keys = [k for k, _ in src]
print(f"SOURCE  {SRC}")
print(f"  keys={len(src_keys)}  lines={src_raw.count(chr(10))}  badlines={len(src_bad)}")
if src_bad:
    for i, l in src_bad:
        print(f"   !! L{i}: {l}")

src_map = dict(src)
ok_all = True

for t in TARGETS:
    p = os.path.join(BASE, f"{t}.lproj", "Localizable.strings")
    raw, entries, bad = parse(p)
    keys = [k for k, _ in entries]
    m = dict(entries)

    # 1. key list identical (order + content)
    keys_equal = (keys == src_keys)
    # 2. placeholders
    ph_ok = True
    ph_fail = []
    for k, v in src:
        if k not in m:
            ph_fail.append(f"{k}: MISSING")
            continue
        if ph(v) != ph(m[k]):
            ph_ok = False
            ph_fail.append(f"{k}: src={ph(v)} dst={ph(m[k])}")
    for k in keys:
        if k not in src_map:
            ph_fail.append(f"{k}: EXTRA key")
    # 3. format
    fmt_ok = (len(bad) == 0)
    # 4. verbatim entries
    verbatim = {}
    for k in ["ocr.lang.zhHans", "ocr.lang.ja", "type.ai", "type.ocr"]:
        verbatim[k] = (m.get(k) == src_map.get(k))
    # 5. encoding: no BOM
    bom = raw.startswith("\ufeff")
    # 6. non-translatable tokens preserved
    tokens = ["DeepSeek", "LibreOffice", "Microsoft Office", "Apple iWork", "Console.app",
              "Scripts/bundle-tools.sh", "Resources/tools", "pdftotext", "OCR", "AI",
              "PDF", "PNG", "Word", "Excel", "PPT", "Markdown", "HTML",
              "https://www.libreoffice.org/download/", "PDFConverter.app/Contents/Resources/tools/",
              "com.local.pdfconverter", "deepseek-chat", "Cmd+Enter", "API Base URL", "API Key"]
    tok_fail = []
    for tok in tokens:
        for k, sv in src:
            if tok in sv and tok not in m.get(k, ""):
                tok_fail.append(f"{k}: missing '{tok}'")
    # 7. bullet / newline structure
    struct_fail = []
    for k, sv in src:
        if k not in m:
            continue
        dv = m[k]
        if sv.count("\n") != dv.count("\n"):
            struct_fail.append(f"{k}: newline count {sv.count(chr(92)+'n')} -> {dv.count(chr(92)+'n')}")
        if sv.count("•") != dv.count("•"):
            struct_fail.append(f"{k}: bullet count {sv.count('•')} -> {dv.count('•')}")
        if sv.count("→") != dv.count("→"):
            struct_fail.append(f"{k}: arrow count {sv.count('→')} -> {dv.count('→')}")

    status = "PASS" if (keys_equal and ph_ok and fmt_ok and bom is False and not tok_fail and not struct_fail
                        and all(verbatim.values())) else "FAIL"
    if status == "FAIL":
        ok_all = False
    print(f"\n[{status}] {t}.lproj/Localizable.strings")
    print(f"  lines={raw.count(chr(10))}  keys={len(keys)}  keylist_identical={keys_equal}  "
          f"placeholders_ok={ph_ok}  format_ok={fmt_ok}  no_bom={not bom}")
    print(f"  verbatim_ok={verbatim}")
    if ph_fail:
        print("  PH FAIL:", ph_fail[:20])
    if bad:
        print("  BAD LINES:", bad[:20])
    if tok_fail:
        print("  TOKEN FAIL:", tok_fail[:20])
    if struct_fail:
        print("  STRUCT FAIL:", struct_fail[:20])

print("\n===== ALL PASS =====" if ok_all else "\n===== SOME FAILED =====")
sys.exit(0 if ok_all else 1)
