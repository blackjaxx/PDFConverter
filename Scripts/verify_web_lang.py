#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验 PDFConverter Web 版多语言接入的一致性。

检查项：
  1. 11 个语言包 key 集合完全一致（含顺序、无重复、无空值）
  2. 各语言包占位符集合与基准语言（zh-CN）一致
  3. index.html / catalog.py 引用的 key 全部存在于语言包中
  4. index.html 中不再残留硬编码中文（语言名白名单除外）
  5. AI 术语统一为「AI」，不出现 KI / IA
  6. 中文残留判定：
       · 拉丁字母系语言（en/fr/es/de/pt-BR/it/ru）：不得含任何汉字
       · zh-TW：不得含简体专用字（简繁同形字不算，见 SIMPLIFIED_ONLY）
       · ja / ko：汉字/韩文本身合法，只拦「整串照抄中文原句」
  7. 死 key 反向体检：语言包里有、但代码里从未引用的 key —— 只报告、不判失败
退出码 0 = 全部通过
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, "web", "static")
LANG_DIR = os.path.join(WEB, "lang")
APP = os.path.join(ROOT, "web", "app")
LANGS = ["zh-CN", "zh-TW", "en", "ja", "ko", "ru", "fr", "es", "de", "pt-BR", "it"]
BASE = "zh-CN"
LATIN = ("en", "fr", "es", "de", "pt-BR", "it", "ru")

issues = []


def fail(msg):
    issues.append(msg)


# ── 跨语言同形词白名单（人工复核：这些词在 zh-TW / ja / ko 中与中文同形且用法正确）──
ALLOWED_SHARED = {
    "Web 版", "清除", "已取消", "{n} 天前", "移除", "{ok}/{total} 可用", "第",
    "附加指令", "日文+英文", "日本語", "拆分 PDF", "加密 PDF", "解密 PDF",
    "AI 摘要 (DeepSeek)", "缺少工具 {tool}", "保存",
}

# ── 简体专用字（简体形 ≠ 繁体形）────────────────────────────────────
# 只收录本项目文案里真实会用到的、且简繁两形确实不同的字。
# 简繁同形字（境/提/效/品/下/整/描/繁/度/于/与/明/行/…）刻意不收，避免误报。
_S2T = {
    "转": "轉", "换": "換", "载": "載", "队": "隊", "页": "頁", "参": "參",
    "数": "數", "语": "語", "选": "選", "设": "設", "环": "環", "点": "點",
    "击": "擊", "务": "務", "时": "時", "间": "間", "标": "標", "题": "題",
    "体": "體", "级": "級", "别": "別", "录": "錄", "图": "圖", "签": "簽",
    "简": "簡", "译": "譯", "总": "總", "结": "結", "论": "論", "证": "證",
    "识": "識", "说": "說", "话": "話", "读": "讀", "写": "寫", "书": "書",
    "见": "見", "买": "買", "卖": "賣", "开": "開", "关": "關", "动": "動",
    "处": "處", "备": "備", "头": "頭", "兴": "興", "举": "舉", "乐": "樂",
    "习": "習", "亚": "亞", "产": "產", "亲": "親", "仅": "僅", "从": "從",
    "仓": "倉", "价": "價", "众": "眾", "优": "優", "会": "會", "传": "傳",
    "伤": "傷", "伦": "倫", "伪": "偽", "侠": "俠", "侣": "侶", "侦": "偵",
    "侧": "側", "侨": "僑", "俭": "儉", "债": "債", "倾": "傾", "偿": "償",
    "储": "儲", "儿": "兒", "党": "黨", "内": "內", "军": "軍", "农": "農",
    "冲": "衝", "决": "決", "况": "況", "冻": "凍", "净": "淨", "凉": "涼",
    "减": "減", "凤": "鳳", "划": "劃", "刘": "劉", "则": "則", "刚": "剛",
    "创": "創", "删": "刪", "剂": "劑", "剑": "劍", "劝": "勸", "办": "辦",
    "势": "勢", "励": "勵", "劳": "勞", "区": "區", "医": "醫", "华": "華",
    "协": "協", "单": "單", "卫": "衛", "厂": "廠", "厅": "廳", "历": "歷",
    "压": "壓", "厌": "厭", "厉": "厲", "县": "縣", "双": "雙", "发": "發",
    "变": "變", "叠": "疊", "叶": "葉", "号": "號", "叹": "嘆", "后": "後",
    "吗": "嗎", "员": "員", "喷": "噴", "团": "團", "园": "園", "围": "圍",
    "国": "國", "圆": "圓", "块": "塊", "坚": "堅", "坏": "壞", "声": "聲",
    "够": "夠", "夹": "夾", "夺": "奪", "奋": "奮", "奖": "獎", "妈": "媽",
    "妇": "婦", "学": "學", "实": "實", "宠": "寵", "审": "審", "导": "導",
    "层": "層", "属": "屬", "岛": "島", "币": "幣", "师": "師", "带": "帶",
    "帮": "幫", "广": "廣", "庄": "莊", "庆": "慶", "库": "庫", "应": "應",
    "废": "廢", "异": "異", "弃": "棄", "张": "張", "弹": "彈", "强": "強",
    "归": "歸", "彻": "徹", "忆": "憶", "态": "態", "怀": "懷", "战": "戰",
    "戏": "戲", "户": "戶", "扑": "撲", "执": "執", "扩": "擴", "扫": "掃",
    "扬": "揚", "担": "擔", "挂": "掛", "据": "據", "损": "損", "摆": "擺",
    "摇": "搖", "摊": "攤", "撑": "撐", "撕": "撕", "敌": "敵", "敢": "敢",
    "断": "斷", "无": "無", "旧": "舊", "显": "顯", "晓": "曉", "晕": "暈",
    "术": "術", "机": "機", "杀": "殺", "杂": "雜", "权": "權", "条": "條",
    "来": "來", "构": "構", "树": "樹", "样": "樣", "检": "檢", "欢": "歡",
    "残": "殘", "气": "氣", "汉": "漢", "没": "沒", "泪": "淚", "洁": "潔",
    "浅": "淺", "测": "測", "济": "濟", "浏": "瀏", "涂": "塗", "渐": "漸",
    "湾": "灣", "满": "滿", "滨": "濱", "灯": "燈", "灵": "靈", "灾": "災",
    "热": "熱", "爱": "愛", "牵": "牽", "状": "狀", "独": "獨", "现": "現",
    "画": "畫", "当": "當", "疗": "療", "监": "監", "盖": "蓋", "盘": "盤",
    "睁": "睜", "码": "碼", "确": "確", "碍": "礙", "礼": "禮", "种": "種",
    "积": "積", "称": "稱", "稳": "穩", "竞": "競", "笔": "筆", "筹": "籌",
    "类": "類", "粮": "糧", "紧": "緊", "纠": "糾", "红": "紅", "纳": "納",
    "纲": "綱", "纸": "紙", "组": "組", "经": "經", "给": "給", "络": "絡",
    "统": "統", "继": "繼", "续": "續", "维": "維", "综": "綜", "编": "編",
    "缘": "緣", "缩": "縮", "网": "網", "联": "聯", "聘": "聘", "聪": "聰",
    "肃": "肅", "肤": "膚", "胜": "勝", "胶": "膠", "脉": "脈", "脏": "臟",
    "脑": "腦", "脸": "臉", "舰": "艦", "艺": "藝", "节": "節", "芜": "蕪",
    "苏": "蘇", "范": "範", "茎": "莖", "荐": "薦", "荡": "蕩", "获": "獲",
    "营": "營", "蓝": "藍", "虽": "雖", "蚀": "蝕", "补": "補", "装": "裝",
    "裤": "褲", "观": "觀", "规": "規", "览": "覽", "觉": "覺", "计": "計",
    "订": "訂", "讨": "討", "训": "訓", "议": "議", "记": "記", "讲": "講",
    "访": "訪", "评": "評", "试": "試", "诗": "詩", "诚": "誠", "诞": "誕",
    "询": "詢", "该": "該", "详": "詳", "误": "誤", "请": "請", "诸": "諸",
    "课": "課", "调": "調", "谈": "談", "谊": "誼", "谋": "謀", "谐": "諧",
    "谓": "謂", "谜": "謎", "谢": "謝", "谨": "謹", "谱": "譜", "贝": "貝",
    "负": "負", "贡": "貢", "财": "財", "责": "責", "贤": "賢", "败": "敗",
    "货": "貨", "质": "質", "贩": "販", "贪": "貪", "购": "購", "贯": "貫",
    "贴": "貼", "贵": "貴", "贷": "貸", "贸": "貿", "费": "費", "贺": "賀",
    "资": "資", "赋": "賦", "赏": "賞", "赐": "賜", "赔": "賠", "赖": "賴",
    "赚": "賺", "赛": "賽", "赞": "贊", "赠": "贈", "赢": "贏", "赶": "趕",
    "趋": "趨", "跃": "躍", "践": "踐", "轮": "輪", "软": "軟", "轻": "輕",
    "较": "較", "辅": "輔", "辆": "輛", "辈": "輩", "辉": "輝", "输": "輸",
    "辞": "辭", "边": "邊", "达": "達", "迁": "遷", "过": "過", "运": "運",
    "还": "還", "这": "這", "进": "進", "远": "遠", "违": "違", "连": "連",
    "迟": "遲", "递": "遞", "逻": "邏", "遗": "遺", "邮": "郵", "郑": "鄭",
    "释": "釋", "针": "針", "钉": "釘", "钓": "釣", "钟": "鐘", "钢": "鋼",
    "钥": "鑰", "钱": "錢", "钻": "鑽", "铁": "鐵", "铃": "鈴", "铅": "鉛",
    "银": "銀", "铜": "銅", "销": "銷", "lock": "鎖", "锋": "鋒", "错": "錯",
    "锡": "錫", "锦": "錦", "键": "鍵", "镇": "鎮", "镜": "鏡", "长": "長",
    "门": "門", "闪": "閃", "闭": "閉", "问": "問", "闲": "閒", "闷": "悶",
    "闹": "鬧", "闻": "聞", "阀": "閥", "阁": "閣", "阅": "閱", "阔": "闊",
    "际": "際", "陆": "陸", "陈": "陳", "险": "險", "隐": "隱", "难": "難",
    "雏": "雛", "雾": "霧", "静": "靜", "韩": "韓", "顶": "頂", "项": "項",
    "顺": "順", "须": "須", "顽": "頑", "顾": "顧", "顿": "頓", "预": "預",
    "领": "領", "颇": "頗", "频": "頻", "颗": "顆", "颜": "顏", "额": "額",
    "风": "風", "飘": "飄", "飞": "飛", "养": "養", "馆": "館", "马": "馬",
    "驱": "驅", "验": "驗", "骂": "罵", "骄": "驕", "骑": "騎", "髅": "髏",
    "鱼": "魚", "鲁": "魯", "鲜": "鮮", "鸟": "鳥", "鸡": "雞", "鸣": "鳴",
    "鹤": "鶴", "麦": "麥", "黄": "黃", "齐": "齊", "龙": "龍", "龟": "龜",
}
SIMPLIFIED_ONLY = set(_S2T.keys())


# ── 读取语言包 ────────────────────────────────────────────────────
def parse_pack(code):
    src = io.open(os.path.join(LANG_DIR, code + ".js"), encoding="utf-8").read()
    body = src[src.index("{"): src.rindex("}") + 1]
    body = re.sub(r",(\s*)\}", "}", body)          # 去尾逗号
    return json.loads(body)


packs = {c: parse_pack(c) for c in LANGS}

# 1. key 集合 / 顺序一致
base_keys = list(packs[BASE].keys())
base_set = set(base_keys)
for c in LANGS:
    ks = list(packs[c].keys())
    if set(ks) != base_set:
        fail(f"[{c}] key 集合不一致：缺 {sorted(base_set - set(ks))} 多 {sorted(set(ks) - base_set)}")
    if ks != base_keys:
        fail(f"[{c}] key 顺序与基准不一致")
if len(base_keys) != len(base_set):
    fail("基准语言包存在重复 key")

# 2. 占位符集合一致 + 无空值
ph = re.compile(r"\{(\w+)\}")
for c in LANGS:
    for k, v in packs[c].items():
        b = set(ph.findall(packs[BASE].get(k, "")))
        s = set(ph.findall(v))
        if b != s:
            fail(f"[{c}] {k} 占位符不一致：基准 {sorted(b)} 实际 {sorted(s)}")
        if not str(v).strip():
            fail(f"[{c}] {k} 为空值")

cat = io.open(os.path.join(APP, "catalog.py"), encoding="utf-8").read()
for key in re.findall(r'"((?:type|cat|param)\.[\w.]+)"', cat):
    if key not in base_set:
        fail(f"catalog.py 的 {key} 在语言包中不存在")

# 3. index.html / catalog.py 引用的 key 必须存在
html = io.open(os.path.join(WEB, "index.html"), encoding="utf-8").read()
used = set()
for m in re.finditer(r"""\b(?:t|tr)\(\s*['"]([\w.]+)['"]""", html):
    used.add(m.group(1))
for m in re.finditer(r"""data-i18n(?:-content|-title)?=['"]([\w.]+)['"]""", html):
    used.add(m.group(1))
for m in re.finditer(r"""tr\(\s*['"]([\w.]*)\s*['"]\s*\+""", html):
    used.add(m.group(1) + "*")
for k in sorted(used):
    if k.endswith("*"):
        prefix = k[:-1]
        if not any(bk.startswith(prefix) for bk in base_set):
            fail(f"index.html 使用的动态 key 前缀「{prefix}」在语言包中无匹配条目")
        continue
    if k not in base_set:
        fail(f"index.html 引用了语言包中不存在的 key：{k}")

# 4. index.html 残留中文
LANE_NAMES = ["简体中文", "繁體中文", "English", "日本語", "한국어",
               "Русский", "Français", "Español", "Deutsch", "Português", "Italiano"]
stripped = re.sub(r"/\*.*?\*/", "", html, flags=re.S)
stripped = re.sub(r"<!--.*?-->", "", stripped, flags=re.S)
# <noscript> 降级提示是唯一允许出现中文的地方（应用本身依赖 JS）
stripped = re.sub(r"<noscript>.*?</noscript>", "", stripped, flags=re.S)
stripped = re.sub(r"//[^\n]*", "", stripped)
for i, line in enumerate(stripped.split("\n"), 1):
    if not re.search(r"[\u4e00-\u9fff]", line):
        continue
    if any(n in line for n in LANE_NAMES):
        continue
    fail(f"index.html 第 {i} 行残留中文：{line.strip()[:90]}")

# 5. AI 术语
#
# 禁止孤立的 KI / IA —— 它们在德语等语言里是常见词，容易与 AI 混淆。
#
# v0.6.3：技术术语白名单 —— `localStorage` 里的 "IA" 会被上面的规则误判，
# 但它显然是浏览器 API 而不是「KI/IA 异写」。
AI_TERM_TECH_EXCEPTIONS = ["localStorage", "sessionStorage"]

for c in LANGS:
    for k, v in packs[c].items():
        # 先剔除白名单术语再检查
        cleaned = v
        for exc in AI_TERM_TECH_EXCEPTIONS:
            cleaned = cleaned.replace(exc, "")
        if re.search(r"(?<![A-Za-z])(KI|IA)(?![A-Za-z])", cleaned):
            fail(f"[{c}] {k} 出现本地化 AI 写法：{v[:60]}")

# 6. 中文残留
for c in LANGS:
    if c in LATIN:
        for k, v in packs[c].items():
            if re.search(r"[\u4e00-\u9fff]", v):
                fail(f"[{c}] {k} 含中文残留：{v[:60]}")
    elif c == "zh-TW":
        for k, v in packs[c].items():
            bad = sorted({ch for ch in v if ch in SIMPLIFIED_ONLY})
            if bad:
                fail(f"[zh-TW] {k} 含简体专用字 {'/'.join(bad)}：{v[:60]}")
    elif c != BASE:   # ja / ko（zh-CN 是源语言自身，不参与比对）
        for k, v in packs[c].items():
            if (v == packs[BASE].get(k) and re.search(r"[\u4e00-\u9fff]", v)
                    and v not in ALLOWED_SHARED):
                fail(f"[{c}] {k} 整串照抄源语言原文，疑似漏翻译：{v[:60]}")

# ── 7. 死 key 反向检查（只报告、不判失败）────────────────────────
#  正向检查只能发现「代码引用了语言包里没有的 key」；反过来，
#  「语言包里有、但代码从未引用」的 key（死 key）会静默累积，这里做反向体检。
#  键集是「基线先行」的资产，预留未接线属合法状态 → **只报告、不判失败**，
#  仅当数量超过基线时额外提示一句。
#
#  现状：139 个 key 全部在用 → 基线 0；后续新增 key 若忘了接线，
#  死 key 数会立刻超过基线并被提示。
KNOWN_UNUSED = 0

LANG_PACK_CODES = set(LANGS)          # 11 个语言包自身不作为引用源
SCAN_EXT = (".py", ".html", ".js", ".json", ".webmanifest")


def strip_py_comments(src):
    """去掉 Python 文档字符串与行注释。
    必须去：catalog.py 的 docstring 里写着 'type.pdfToPNG' 这类示例，
    不去掉会把「已从 ConversionType 列表删掉」的类型误判成仍在使用。"""
    src = re.sub(r'"""[\s\S]*?"""', '""', src)
    src = re.sub(r"'''[\s\S]*?'''", "''", src)
    return re.sub(r"#[^\n]*", "", src)


def strip_js_comments(src):
    """去掉 JS/HTML 注释；**引号内的内容原样保留**。

    必须保护字符串。早期的实现直接用 `re.sub(r"/\\*[\\s\\S]*?\\*/", "", src)` 删块注释，
    会把字符串里的 `/*`（例如 `input.accept = 'image/*'`）误当成块注释起点，
    从此往后整段代码被吞掉——表现为「一批 key 突然变成死 key」，
    而且是**静默**的：校验不报错，只是引用统计悄悄失真，
    既会误报死 key，也会掩盖真正漏接线的 key。

    为什么不是逐字符扫描？因为 index.html 是 HTML + JS 混合文件，
    HTML 属性里的引号（`class='x'`）会让「当前是否在字符串内」的状态判断错乱，
    反而吞掉更多内容。

    因此采用「先摘出引号内容 → 剥注释 → 放回去」的三步法：
    引号内容既不会被当成注释，也完整保留——死 key 检测本来就要在字符串里找 key。
    """
    store: list[str] = []

    def _keep(m):
        store.append(m.group(0))
        return f"\x00{len(store) - 1}\x00"

    # 单引号 / 双引号 / 反引号内容，以及 HTML 注释
    protected = re.sub(r"'[^'\n]*'|\"[^\"\n]*\"|`[^`\n]*`", _keep, src)
    protected = re.sub(r"/\*[\s\S]*?\*/", "", protected)
    protected = re.sub(r"<!--[\s\S]*?-->", "", protected)
    protected = re.sub(r"(?<!:)//[^\n]*", "", protected)
    return re.sub(r"\x00(\d+)\x00", lambda m: store[int(m.group(1))], protected)


def reference_files():
    """收集所有可能引用语言包 key 的源文件（排除 11 个语言包自身）。"""
    out = []
    for root, _dirs, files in os.walk(os.path.join(ROOT, "web")):
        for f in sorted(files):
            if not f.endswith(SCAN_EXT):
                continue
            if os.path.basename(root) == "lang" and \
                    os.path.splitext(f)[0] in LANG_PACK_CODES:
                continue
            out.append(os.path.join(root, f))
    return sorted(out)


REF_SOURCES = []
for _p in reference_files():
    _s = io.open(_p, encoding="utf-8", errors="ignore").read()
    _s = strip_py_comments(_s) if _p.endswith(".py") else strip_js_comments(_s)
    REF_SOURCES.append((os.path.relpath(_p, ROOT), _s))

# (a) 字面量引用：'status.pending' / "param.pageRange" / data-i18n="meta.appTitle" 等
#     对照 docs/TERMINOLOGY.md §4.7：必须做「全量带引号字面量」匹配，
#     只认 t()/tr() 直接调用形态会把 status.* / drop.hintTypes* 误判成孤儿。
referenced = set()
src_hits = {}
for _path, _src in REF_SOURCES:
    _hits = set()
    for _lit in re.findall(r"""['"]([A-Za-z][\w]*(?:\.[\w]+)+)['"]""", _src):
        if _lit in base_set:
            _hits.add(_lit)
    if _hits:
        src_hits[_path] = len(_hits)
        referenced |= _hits

# (b) 动态命名空间引用：源码里没有字面量、运行时才拼出来的 key
#       · catalog.py:  name_key = f"type.{self.key}"
#       · index.html:  tr(j.type ? 'type.' + j.type : '', ...)
#     这类 key 只能按「命名空间 + 运行时取值集合」判定，否则会整片误判为死 key。
CAT_SRC = ""
for _path, _src in REF_SOURCES:
    if _path.replace(os.sep, "/") == "web/app/catalog.py":
        CAT_SRC = _src
        break

_cat_block = ""
_m = re.search(r"CATEGORIES[^=]*=\s*\[(.*?)\n\]", CAT_SRC, re.S)
if _m:
    _cat_block = _m.group(1)

NS_RESOLVE = {
    # type.* → ConversionType 列表里的 key
    "type": set(re.findall(r'ConversionType\("([^"]+)"', CAT_SRC)),
    # cat.*  → CATEGORIES 列表里的 key
    "cat": set(re.findall(r'\("([^"]+)",', _cat_block)),
}

DYNAMIC_NS = set()
for _path, _src in REF_SOURCES:
    DYNAMIC_NS |= set(re.findall(r"""f['"]([a-z][\w]*)\.\{""", _src))   # f"ns.{x}"
    DYNAMIC_NS |= set(re.findall(r"""['"]([a-z][\w]*\.)['"]\s*\+""", _src))  # 'ns.' + x
DYNAMIC_NS = {ns.rstrip(".") for ns in DYNAMIC_NS}

unresolved_ns = set()
for _ns in sorted(DYNAMIC_NS):
    if _ns in NS_RESOLVE:
        _hit = 0
        for _suffix in NS_RESOLVE[_ns]:
            _k = "%s.%s" % (_ns, _suffix)
            if _k in base_set:
                referenced.add(_k)
                _hit += 1
        if _hit:
            src_hits["动态拼接 %s.*（catalog.py）" % _ns] = _hit
    else:
        # 该命名空间的运行时取值无法静态枚举 —— 保守起见不误报，
        # 整命名空间视为已引用（并在输出里提示）
        unresolved_ns.add(_ns)
        referenced |= {k for k in base_set if k.startswith(_ns + ".")}

# 死 key = 语言包里有、但任何引用源都没用到
dead_by_pack = {c: sorted(set(packs[c].keys()) - referenced) for c in LANGS}
dead = dead_by_pack[BASE]

# ── 输出 ──────────────────────────────────────────────────────────
print("=" * 62)
print("PDF Converter Web —— 多语言一致性校验")
print("=" * 62)
for c in LANGS:
    print(f"  {c:6s} {len(packs[c]):3d} keys")
print(f"  基准：{BASE}；index.html 引用 {len([u for u in used if not u.endswith('*')])} 个 key")
print("-" * 62)

# 死 key 反向体检结果（只报告，不影响判定）
_pack_dead_sets = {tuple(v) for v in dead_by_pack.values()}
print(f"[INFO] 死 key 反向检查：引用源 {len(REF_SOURCES)} 个文件；"
      f"{BASE}.js 未被引用 key {len(dead)} 个")
if dead:
    print(f"       web/static/lang/{BASE}.js 有 {len(dead)} 个未被引用的 key：")
    print("       " + ", ".join(dead))
    print("       这些可能是待接线的预留 key，不影响功能")
    _ns_count = {}
    for _k in dead:
        _ns_count[_k.split(".")[0]] = _ns_count.get(_k.split(".")[0], 0) + 1
    print("       分布：" + " · ".join("%s×%d" % (n, c)
                                     for n, c in sorted(_ns_count.items())))
else:
    print(f"       {len(base_set)} 个 key 全部被引用，无死 key")
if len(_pack_dead_sets) == 1:
    print(f"       11 个语言包 key 集合一致 → 死 key 集合相同（各 {len(dead)} 个）")
else:
    print(f"[NOTE] 各语言包死 key 集合不一致："
          f"{ {c: len(v) for c, v in dead_by_pack.items()} }")
if len(dead) > KNOWN_UNUSED:
    print(f"[NOTE] 未引用 key 数（{len(dead)}）超过基线（{KNOWN_UNUSED}），"
          f"可能有新 key 未接线")
if src_hits:
    print("       引用来源：" + " · ".join(
        "%s %d" % (os.path.basename(p), n)
        for p, n in sorted(src_hits.items(), key=lambda kv: -kv[1])[:6]))
if unresolved_ns:
    print(f"[INFO] 动态命名空间 {', '.join(sorted(unresolved_ns))} "
          f"的运行时取值无法静态枚举，已保守视为已引用")
print("-" * 62)
if issues:
    for m in issues:
        print("[FAIL] " + m)
    print("=" * 62)
    print(f"共 {len(issues)} 项问题")
    sys.exit(1)
print("[PASS] 全部检查通过")
print("===== ALL PASS =====")
sys.exit(0)
