/*!
 * PDF Converter Web —— 多语言清单与加载器
 *
 * 架构：
 *   · 11 个静态语言包：web/static/lang/<code>.js，每个挂一个全局对象
 *     window.WEB_LANG_XXX = { "语义化英文 key": "译文" }
 *   · 本文件负责：语言清单、按需注入 <script> 加载、DOM 即时替换、
 *     URL 参数同步、偏好持久化，以及全局 t() 查表函数
 *   · 纯原生 JS，无构建工具、无 npm 依赖
 *   · 任何语言包加载失败 → 一律回退简体中文（HTML 原文即为简体中文）
 *
 * 语言优先级：?lang=xxx  >  localStorage  >  简体中文（默认）
 * 译文基线：docs/TERMINOLOGY.md
 */
(function () {
  'use strict';

  /* ── 语言清单（与门面页 / 桌面版完全一致的 11 种） ─────────────── */
  var LANGS = [
    { code: 'zh-CN', name: '简体中文',   file: 'zh-CN.js', global: 'WEB_LANG_ZH_CN' },
    { code: 'zh-TW', name: '繁體中文',   file: 'zh-TW.js', global: 'WEB_LANG_ZH_TW' },
    { code: 'en',    name: 'English',    file: 'en.js',    global: 'WEB_LANG_EN' },
    { code: 'ja',    name: '日本語',      file: 'ja.js',    global: 'WEB_LANG_JA' },
    { code: 'ko',    name: '한국어',      file: 'ko.js',    global: 'WEB_LANG_KO' },
    { code: 'ru',    name: 'Русский',     file: 'ru.js',    global: 'WEB_LANG_RU' },
    { code: 'fr',    name: 'Français',   file: 'fr.js',    global: 'WEB_LANG_FR' },
    { code: 'es',    name: 'Español',    file: 'es.js',    global: 'WEB_LANG_ES' },
    { code: 'de',    name: 'Deutsch',    file: 'de.js',    global: 'WEB_LANG_DE' },
    { code: 'pt-BR', name: 'Português',  file: 'pt-BR.js', global: 'WEB_LANG_PT_BR' },
    { code: 'it',    name: 'Italiano',   file: 'it.js',    global: 'WEB_LANG_IT' }
  ];

  // 语言包路径相对本加载器解析（index.html 可能挂在 / 或 /static/ 下）
  var BASE = (function () {
    var cur = document.currentScript;
    if (cur && cur.src) return cur.src.replace(/[^/]*$/, '');
    return 'lang/';
  })();

  var DEFAULT_CODE = 'zh-CN';
  var STORE_KEY = 'pdfconverter.lang';

  var cache = Object.create(null);   // code -> 语言包（扁平的 key → 译文）
  var current = null;                // 当前语言包（null = 回退简体中文）
  var currentCode = null;            // 当前语言代码（与 current 分离：语言包本身只有 key→译文）
  var sel = null;                    // 语言选择器 <select>
  var origText = new WeakMap();      // 元素 -> 原始文本（简体中文，最终回退）
  var origTitle = '';
  var origAppTitle = '';
  var listeners = [];                // 语言切换后的回调（供应用重绘动态内容）
  var readyResolve = null;
  // 语言包就绪信号：应用层等它 resolve 后再首次渲染，避免首帧出现空文案
  var ready = new Promise(function (resolve) { readyResolve = resolve; });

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
    return loadScript(BASE + meta.file)
      .then(function () {
        var p = window[meta.global];
        if (!p) throw new Error('bad pack: ' + meta.code);
        cache[meta.code] = p;
        return p;
      })
      .catch(function () {
        // 目标语言包加载失败 → 回退简体中文（zh-CN 语言包即中文兜底文案）
        if (meta.code !== DEFAULT_CODE) return loadPack(DEFAULT_CODE);
        return null;
      });
  }

  /* ── 翻译查表 ─────────────────────────────────────────────── */
  /**
   * t(key, fallback) —— 查当前语言包；查不到时回退到 fallback（通常是后端原文）。
   * 支持 {name} 占位符：t('time.minutesAgo', { n: 5 })
   */
  function t(key, fallback, params) {
    if (!key) return fallback != null ? fallback : '';
    var v = (current && current[key] != null) ? current[key] : null;
    if (v == null) v = (fallback != null) ? fallback : key;
    if (params) {
      Object.keys(params).forEach(function (k) {
        v = String(v).replace(new RegExp('\\{' + k + '\\}', 'g'), params[k]);
      });
    }
    return v;
  }

  /* ── DOM / meta 更新 ──────────────────────────────────────── */
  function setMetaContent(attr, value, content) {
    if (content == null) return;
    var el = document.querySelector('meta[' + attr + '="' + value + '"]');
    if (el) el.setAttribute('content', content);
  }

  function apply() {
    var map = current || null;
    var list, i, el, k, v;

    list = document.querySelectorAll('[data-i18n]');
    for (i = 0; i < list.length; i++) {
      el = list[i];
      k = el.getAttribute('data-i18n');
      v = (map && map[k] != null) ? map[k] : origText.get(el);
      if (v != null) el.textContent = v;
    }

    list = document.querySelectorAll('[data-i18n-content]');
    for (i = 0; i < list.length; i++) {
      el = list[i];
      k = el.getAttribute('data-i18n-content');
      v = (map && map[k] != null) ? map[k] : null;
      if (v != null) el.setAttribute('content', v);
    }

    list = document.querySelectorAll('[data-i18n-title]');
    for (i = 0; i < list.length; i++) {
      el = list[i];
      k = el.getAttribute('data-i18n-title');
      v = (map && map[k] != null) ? map[k] : null;
      if (v != null) el.setAttribute('title', v);
    }

    document.documentElement.lang = currentCode || DEFAULT_CODE;

    var title = (map && map['meta.title'] != null) ? map['meta.title'] : origTitle;
    if (title) document.title = title;

    var appTitle = (map && map['meta.appTitle'] != null) ? map['meta.appTitle'] : origAppTitle;
    if (appTitle) setMetaContent('name', 'apple-mobile-web-app-title', appTitle);

    if (sel) sel.value = currentCode || DEFAULT_CODE;

    // manifest 的 lang 字段跟随界面语言（后端按 ?lang= 返回对应内容）
    var mf = document.getElementById('manifestLink');
    if (mf) {
      try {
        mf.setAttribute('href', '/manifest.webmanifest?lang=' + encodeURIComponent(currentCode || DEFAULT_CODE));
      } catch (e) {}
    }

    // 通知应用层重绘动态内容（侧边栏类型列表、参数面板、任务队列等）
    for (i = 0; i < listeners.length; i++) {
      try { listeners[i](); } catch (e) {}
    }
  }

  /* ── URL 同步（?lang=xx，history.replaceState，不刷新页面） ── */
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
      current = pack || null;                 // null → 全部兜底为简体中文
      // 回退后 currentCode 应为实际生效的语言（zh-CN）
      currentCode = current ? (cache[meta.code] ? meta.code : DEFAULT_CODE) : DEFAULT_CODE;
      apply();
      var active = currentCode;
      if (persist) {
        try { localStorage.setItem(STORE_KEY, active); } catch (e) {}
        syncUrl(active);
      }
      return active;
    });
  }

  /** 注册语言切换后的回调（应用层用它重绘动态区域） */
  function onChange(fn) {
    if (typeof fn === 'function') listeners.push(fn);
  }

  /* ── 启动 ─────────────────────────────────────────────────── */
  function boot() {
    var list, i, el;

    // 快照简体中文原文，作为最终回退
    list = document.querySelectorAll('[data-i18n]');
    for (i = 0; i < list.length; i++) { el = list[i]; origText.set(el, el.textContent); }
    origTitle = document.title;
    var m = document.querySelector('meta[name="apple-mobile-web-app-title"]');
    origAppTitle = m ? m.getAttribute('content') : '';

    sel = document.getElementById('langSelect');
    var want = detect();
    if (sel) {
      // 目标语言先算出来，option 直接带上 selected —— 首帧就是正确的那一项
      var opts = '', j;
      for (j = 0; j < LANGS.length; j++) {
        opts += '<option value="' + LANGS[j].code + '"' +
                (want && LANGS[j].code === want.code ? ' selected' : '') +
                '>' + LANGS[j].name + '</option>';
      }
      sel.innerHTML = opts;
      sel.addEventListener('change', function (e) { setLang(e.target.value, true); });
    }

    loadPack(want ? want.code : DEFAULT_CODE).then(function (pack) {
      current = pack || null;
      currentCode = current ? want.code : DEFAULT_CODE;
      apply();
      syncUrl(currentCode);
      document.documentElement.removeAttribute('data-lang-pending');
      if (readyResolve) { readyResolve(currentCode); readyResolve = null; }
    });

    window.addEventListener('popstate', function () {
      var w = detect();
      if (w && w.code !== currentCode) setLang(w.code, false);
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
    getLang: function () { return currentCode || DEFAULT_CODE; },
    detect: detect,
    t: t,
    onChange: onChange,
    ready: ready
  };
  window.t = t;   // 应用内脚本直接调用 t('key')

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
