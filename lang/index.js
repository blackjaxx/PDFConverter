/*!
 * PDF Converter —— 多语言清单与加载器（门面页 index.html 使用）
 *
 * 架构：
 *   · 11 个静态语言包：lang/<code>.js，每个挂一个全局对象 window.LANG_XXX = { code, name, map }
 *   · 本文件负责：语言清单、按需注入 <script> 加载、DOM 即时替换、URL 参数同步、偏好持久化
 *   · 纯原生 JS，无构建工具、无 npm 依赖
 *   · 任何语言包加载失败 → 一律回退到简体中文（HTML 原文即为简体中文）
 *
 * 语言优先级：?lang=xxx  >  localStorage  >  简体中文（默认）
 *
 * 占位符：文案里的 {name} 会被替换为 data-i18n-params 提供的同名参数
 *         （JSON 字符串），语义与 Web 版 t(key, fallback, params) 一致。
 *         例：<span data-i18n="a.b" data-i18n-params='{"n":23}'>…</span>
 *         当前 111 个 key 均不含占位符，此能力为前向兼容预留。
 */

(function () {
  'use strict';

  /* ── 语言清单（与 mac-model-fit 完全一致的 11 种）───────────── */
  var LANGS = [
    { code: 'zh-CN', name: '简体中文',   file: 'lang/zh-CN.js', global: 'LANG_ZH_CN', readme: { file: 'README.md', matrix: '功能矩阵' } },
    { code: 'zh-TW', name: '繁體中文',   file: 'lang/zh-TW.js', global: 'LANG_ZH_TW', readme: { file: 'README.zh-TW.md', matrix: '功能矩陣' } },
    { code: 'en',    name: 'English',    file: 'lang/en.js',    global: 'LANG_EN', readme: { file: 'README.en.md', matrix: 'feature-matrix' } },
    { code: 'ja',    name: '日本語',      file: 'lang/ja.js',    global: 'LANG_JA', readme: { file: 'README.ja.md', matrix: '機能マトリクス' } },
    { code: 'ko',    name: '한국어',      file: 'lang/ko.js',    global: 'LANG_KO', readme: { file: 'README.ko.md', matrix: '기능-매트릭스' } },
    { code: 'ru',    name: 'Русский',     file: 'lang/ru.js',    global: 'LANG_RU', readme: { file: 'README.ru.md', matrix: 'матрица-возможностей' } },
    { code: 'fr',    name: 'Français',   file: 'lang/fr.js',    global: 'LANG_FR', readme: { file: 'README.fr.md', matrix: 'matrice-des-fonctionnalités' } },
    { code: 'es',    name: 'Español',    file: 'lang/es.js',    global: 'LANG_ES', readme: { file: 'README.es.md', matrix: 'matriz-de-funcionalidades' } },
    { code: 'de',    name: 'Deutsch',    file: 'lang/de.js',    global: 'LANG_DE', readme: { file: 'README.de.md', matrix: 'funktionsmatrix' } },
    { code: 'pt-BR', name: 'Português',  file: 'lang/pt-BR.js', global: 'LANG_PT_BR', readme: { file: 'README.pt-BR.md', matrix: 'matriz-de-recursos' } },
    { code: 'it',    name: 'Italiano',   file: 'lang/it.js',    global: 'LANG_IT', readme: { file: 'README.it.md', matrix: 'matrice-delle-funzionalità' } }
  ];

  var DEFAULT_CODE = 'zh-CN';
  var STORE_KEY = 'pdfconverter.lang';

  var cache = Object.create(null);   // code -> 语言包
  var current = null;                // 当前语言包（null = 回退简体中文）
  var sel = null;                    // 语言选择器 <select>
  var origText = new WeakMap();      // 元素 -> 原始文本（简体中文，最终回退）
  var origAlt = new WeakMap();       // 元素 -> 原始 alt
  var origTitle = '';
  var origMeta = {};

  /* ── 语言匹配 ─────────────────────────────────────────────── */
  function findLang(code) {
    if (!code) return null;
    var c = String(code).trim().toLowerCase();
    if (!c) return null;
    var i, base;
    for (i = 0; i < LANGS.length; i++) {
      if (LANGS[i].code.toLowerCase() === c) return LANGS[i];
    }
    base = c.split('-')[0];
    if (base === 'zh') {
      if (/tw|hk|mo|hant/.test(c)) return findLang('zh-TW');
      return findLang('zh-CN');
    }
    if (base === 'pt') return findLang('pt-BR');
    for (i = 0; i < LANGS.length; i++) {
      if (LANGS[i].code.toLowerCase().split('-')[0] === base) return LANGS[i];
    }
    return null;
  }

  function detect() {
    var q = null, saved = null;
    try { q = new URLSearchParams(location.search).get('lang'); } catch (e) {}
    if (!q) {
      try {
        var h = (location.hash || '').replace(/^#/, '');
        if (/^lang=/i.test(h)) q = decodeURIComponent(h.slice(5));
      } catch (e) {}
    }
    try { saved = localStorage.getItem(STORE_KEY); } catch (e) {}
    return findLang(q) || findLang(saved) || findLang(DEFAULT_CODE);
  }

  /* ── 语言包按需加载 ───────────────────────────────────────── */
  function loadScript(src) {
    return new Promise(function (resolve, reject) {
      var s = document.createElement('script');
      s.src = src;
      s.async = false;
      s.onload = function () { resolve(true); };
      s.onerror = function () { reject(new Error('load failed: ' + src)); };
      document.head.appendChild(s);
    });
  }

  function loadPack(code) {
    var meta = findLang(code);
    if (!meta) return Promise.resolve(null);
    if (cache[meta.code]) return Promise.resolve(cache[meta.code]);
    return loadScript(meta.file)
      .then(function () {
        var p = window[meta.global];
        if (!p || !p.map) throw new Error('bad pack: ' + meta.code);
        cache[meta.code] = p;
        return p;
      })
      .catch(function () { return null; });   // 失败 → null → 回退简体中文
  }

  /* ── DOM / meta 更新 ──────────────────────────────────────── */
  function metaContent(attr, value) {
    var el = document.querySelector('meta[' + attr + '="' + value + '"]');
    return el ? el.getAttribute('content') : '';
  }

  function setMetaContent(attr, value, content) {
    if (content == null) return;
    var el = document.querySelector('meta[' + attr + '="' + value + '"]');
    if (el) el.setAttribute('content', content);
  }

  function pick(map, key, fallback) {
    if (map && map[key] != null) return map[key];
    return fallback;
  }

  /* ── 占位符插值（与 Web 版 t() 同语义）：{name} → params[name] ── */
  function interp(v, params) {
    if (v == null || !params) return v;
    return String(v).replace(/\{(\w+)\}/g, function (m, key) {
      return (key in params) ? params[key] : m;
    });
  }

  function paramsOf(el) {
    var raw = el.getAttribute('data-i18n-params');
    if (!raw) return null;
    try { return JSON.parse(raw); } catch (e) { return null; }
  }


  /* ── 文档链接：按当前语言指向各自的 README ─────────────────── */
  var REPO_BLOB = 'https://github.com/blackjaxx/PDFConverter/blob/master/';

  function applyDocLinks() {
    var code = current ? current.code : DEFAULT_CODE;
    var entry = null, i, list, el, key, href;
    for (i = 0; i < LANGS.length; i++) {
      if (LANGS[i].code === code) { entry = LANGS[i]; break; }
    }
    if (!entry) return;

    list = document.querySelectorAll('[data-doc-readme]');
    for (i = 0; i < list.length; i++) {
      el = list[i];
      key = el.getAttribute('data-doc-readme');
      href = REPO_BLOB + entry.readme.file;
      if (key && entry.readme[key]) href += '#' + encodeURIComponent(entry.readme[key]);
      el.setAttribute('href', href);
    }

    list = document.querySelectorAll('[data-doc-arch]');
    for (i = 0; i < list.length; i++) {
      list[i].setAttribute('href', REPO_BLOB + 'docs/ARCHITECTURE.md');
    }
  }

  function apply() {
    var map = (current && current.map) ? current.map : null;
    var list, i, el, k, v;

    list = document.querySelectorAll('[data-i18n]');
    for (i = 0; i < list.length; i++) {
      el = list[i];
      k = el.getAttribute('data-i18n');
      v = (map && map[k] != null) ? map[k] : origText.get(el);
      if (v != null) el.textContent = interp(v, paramsOf(el));
    }

    list = document.querySelectorAll('[data-i18n-alt]');
    for (i = 0; i < list.length; i++) {
      el = list[i];
      k = el.getAttribute('data-i18n-alt');
      v = (map && map[k] != null) ? map[k] : origAlt.get(el);
      if (v != null) el.setAttribute('alt', v);
    }

    document.documentElement.lang = current ? current.code : DEFAULT_CODE;

    var t = (map && map['meta.title'] != null) ? map['meta.title'] : origTitle;
    if (t) document.title = t;

    setMetaContent('name', 'description', pick(map, 'meta.description', origMeta.description));
    setMetaContent('property', 'og:title', pick(map, 'meta.og_title', origMeta.ogTitle));
    setMetaContent('property', 'og:description', pick(map, 'meta.og_desc', origMeta.ogDesc));
    setMetaContent('name', 'twitter:title', pick(map, 'meta.twitter_title', origMeta.twTitle));
    setMetaContent('name', 'twitter:description', pick(map, 'meta.twitter_desc', origMeta.twDesc));

    if (sel) sel.value = current ? current.code : DEFAULT_CODE;

    applyDocLinks();
  }

  /* ── URL 同步（?lang=xx，history.replaceState，不刷新页面）─── */
  function syncUrl(code) {
    try {
      var u = new URL(location.href);
      u.searchParams.set('lang', code);
      history.replaceState(null, '', u.pathname + u.search + u.hash);
    } catch (e) {
      try { history.replaceState(null, '', '?lang=' + encodeURIComponent(code) + location.hash); } catch (e2) {}
    }
  }

  /* ── 对外 API ─────────────────────────────────────────────── */
  function setLang(code, persist) {
    var meta = findLang(code);
    if (!meta) return Promise.resolve();
    return loadPack(meta.code).then(function (pack) {
      current = pack || null;                 // null → apply() 用简体中文原文
      apply();
      var active = current ? current.code : DEFAULT_CODE;
      if (persist) {
        try { localStorage.setItem(STORE_KEY, active); } catch (e) {}
        syncUrl(active);
      }
      return active;
    });
  }

  /* ── 启动 ─────────────────────────────────────────────────── */
  function boot() {
    var list, i, el;

    // 快照简体中文原文，作为最终回退
    list = document.querySelectorAll('[data-i18n]');
    for (i = 0; i < list.length; i++) { el = list[i]; origText.set(el, el.textContent); }
    list = document.querySelectorAll('[data-i18n-alt]');
    for (i = 0; i < list.length; i++) { el = list[i]; origAlt.set(el, el.getAttribute('alt')); }
    origTitle = document.title;
    origMeta = {
      description: metaContent('name', 'description'),
      ogTitle: metaContent('property', 'og:title'),
      ogDesc: metaContent('property', 'og:description'),
      twTitle: metaContent('name', 'twitter:title'),
      twDesc: metaContent('name', 'twitter:description')
    };

    sel = document.getElementById('lang-sel');
    if (sel) {
      var opts = '', j;
      for (j = 0; j < LANGS.length; j++) {
        opts += '<option value="' + LANGS[j].code + '">' + LANGS[j].name + '</option>';
      }
      sel.innerHTML = opts;
      sel.addEventListener('change', function (e) { setLang(e.target.value, true); });
    }

    var want = detect();
    loadPack(want ? want.code : DEFAULT_CODE).then(function (pack) {
      current = pack || null;
      apply();
      syncUrl(current ? current.code : DEFAULT_CODE);
      document.documentElement.removeAttribute('data-lang-pending');
    });

    window.addEventListener('popstate', function () {
      var w = detect();
      if (w && (!current || current.code !== w.code)) setLang(w.code, false);
    });
  }

  // 早期检测：目标语言非默认时先隐藏正文，避免闪一下简体中文
  var early = detect();
  if (early && early.code !== DEFAULT_CODE) {
    document.documentElement.setAttribute('data-lang-pending', '');
  }
  setTimeout(function () {
    document.documentElement.removeAttribute('data-lang-pending');
  }, 3000);

  // 对外暴露，便于调试与自动化验证
  window.PDFConverterI18n = {
    langs: LANGS,
    setLang: setLang,
    getLang: function () { return current ? current.code : DEFAULT_CODE; },
    detect: detect
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
