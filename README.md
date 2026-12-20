**🌐 文档语言**

<div>
<span title="简体中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #0071e3; border-radius:12px; font-size:12px; font-weight:700; line-height:18px; color:#ffffff; background-color:#0071e3;">简体中文</span>
<a href="README.zh-TW.md" title="繁體中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">繁體中文</a>
<a href="README.en.md" title="English" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">English</a>
<a href="README.ja.md" title="日本語" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">日本語</a>
<a href="README.ko.md" title="한국어" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">한국어</a>
<a href="README.ru.md" title="Русский" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Русский</a>
<a href="README.fr.md" title="Français" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Français</a>
<a href="README.es.md" title="Español" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Español</a>
<a href="README.de.md" title="Deutsch" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Deutsch</a>
<a href="README.pt-BR.md" title="Português" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Português</a>
<a href="README.it.md" title="Italiano" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Italiano</a>
</div>

# PDF Converter

> [!WARNING]
> **⚠️ 正在使用 v0.6.0 或更早版本？请立即升级到 v0.6.1**
>
> v0.5.2 的 DMG 存在打包缺陷：内置的 CLI 工具因动态库路径错误而无法启动，
> 导致 **PDF 转图片、转文本、OCR、压缩等功能全部无法使用**（只有合并/拆分/加密可用）。
> v0.6.0 已修复该问题。
>
> [⬇️ 下载 v0.6.1](https://github.com/blackjaxx/PDFConverter/releases/latest)

**双形态 PDF 转换器：原生 macOS 桌面版 + Web 版，27 种转换类型（Web 版 28 种），离线可用。**

拖进一个 PDF，导出图片、文本、Word、Excel、可搜索 PDF、Markdown——桌面版全程不联网。

![应用图标](docs/app-icon-preview.png)

![Web 版界面](docs/web-ui.png)

[![macOS](https://img.shields.io/badge/macOS-13%2B-0071e3?style=flat)](https://www.apple.com/macos/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/blackjaxx/PDFConverter?style=flat)](https://github.com/blackjaxx/PDFConverter/stargazers)
[![Release](https://img.shields.io/github/v/release/blackjaxx/PDFConverter?label=Release&color=blue)](https://github.com/blackjaxx/PDFConverter/releases)

## 为什么选它

| | **PDF Converter** | Stirling-PDF | LocalPDF |
|---|---|---|---|
| **形态** | 原生 macOS 桌面版 **+** Web 版 | 仅 Web / 服务端 | 仅 macOS 桌面版 |
| **自带工具链** | ✅ 37MB 内含 Poppler / qpdf / Ghostscript / Tesseract | ❌ 依赖 Java 与外部工具 | ⚠️ 仅 qpdf |
| **完全离线** | ✅ 含 AI（可接本机模型） | ⚠️ 需先部署 | ✅ |
| **AI 端点** | ✅ 任意 OpenAI 兼容，含 Ollama 本地模型 | ⚠️ 官方云服务 + credits | ⚠️ 仅内置本地模型 |
| **两端引擎语义一致** | ✅ 跨端校验脚本锁定 | — | — |
| **功能数量** | 27 种 | 60+ 种 | 16 种 |
| **许可证** | MIT（无企业版） | MIT + 商业版 | MIT |

**三句话说清差异：**

1. **两种形态是同一套代码。** 桌面版（Swift / PDFKit）与 Web 版（Python / PyMuPDF）共用同一份转换类型目录、产物命名规则与扩展名白名单，并由跨端校验脚本锁定一致——不会出现「同一个文件在两端转出不同名字」。
2. **AI 可以完全不出网。** 协议是 OpenAI 兼容的，指向本机 Ollama 就能离线跑摘要 / 翻译 / PDF→Markdown，PDF 全程不离开这台机器。
3. **工具链自包含。** DMG 只有 37MB，却内含 5 个 CLI 工具，还做了可重定位处理（dylib 路径改写 + 「干净机器检查」硬性关卡）——换一台没装 Homebrew 的 Mac 也能直接跑。

> 工具数量上 Stirling-PDF（60+）明显更多，本项目不打算拼数量。
> 这里的取舍是：**每一类工具都做到能真正用，而不是摆在那里。**

## 快速开始

**桌面版（macOS 13+）** —— 三选一：

```bash
# ① Homebrew（推荐；会自动清除隔离标记，不必手动 xattr）
brew install --cask blackjaxx/pdfconverter/pdfconverter

# ② 手动下载 DMG
#    从 Releases 下载 .dmg，拖进 Applications，然后：
xattr -cr /Applications/PDFConverter.app   # 清除未签名应用的隔离标记

# ③ 校验下载完整性（每个 Release 都附 SHA256SUMS）
shasum -a 256 -c SHA256SUMS
```

> 应用目前**未做 Apple 代码签名与公证**（需要付费的开发者账号）。
> 同赛道的 LocalPDF / Folio PDF / Paperwing 同样未公证，因此这是可以反超的点：
> 仓库里已备好 `Scripts/notarize.sh`，配置好开发者账号的三个 secrets 即可启用。

**Web 版（任意系统，一条命令）**：

```bash
cd web && docker compose up -d --build
# 浏览器打开 http://localhost:8000
```

Docker 镜像已内置 Poppler / qpdf / Ghostscript / Tesseract / LibreOffice，开箱即用。项目主页：<https://blackjaxx.github.io/PDFConverter/>

<details>
<summary><b>🧩 镜像体积：完整版 vs 精简版</b></summary>

完整镜像把 **LibreOffice**（约 1GB）和 **Chromium**（约 400MB）都打进去，
好覆盖 Office 互转与 HTML → PDF。只需要处理 PDF 的话，用精简镜像：

```bash
cd web && PDFCONV_DOCKERFILE=Dockerfile.slim docker compose up -d --build
```

| 镜像 | 体积 | 覆盖能力 |
|---|---|---|
| `web/Dockerfile`（完整） | **972 MB** | 27 种转换类型全支持 |
| `web/Dockerfile.slim`（精简） | **323 MB** | 少 LibreOffice 与 Chromium → 少 Office 互转与 HTML → PDF |

> 省下 **649 MB**（体积数字由 CI 实测，不是估的：`.github/workflows/ci.yml` 的
> `Docker image sizes` job 会真的把两个镜像构建出来量大小）。
> 精简镜像**不需要任何额外配置**：界面会自动隐藏用不到的类型
> （缺工具的转换类型本来就不显示），少的就是 LibreOffice 与 Chromium 那两类。

</details>

### Web 版 API

FastAPI 自带交互式文档，容器起来就能直接调：

| 端点 | 内容 |
|---|---|
| `http://localhost:8000/docs` | Swagger UI，可直接试调每个接口 |
| `http://localhost:8000/redoc` | ReDoc（更适合阅读） |
| `http://localhost:8000/openapi.json` | OpenAPI 规范（机器可读，给其他工具用） |

```bash
# 导出规范，看看有哪些接口
curl -s http://localhost:8000/openapi.json | python3 -c "import json,sys; print(*json.load(sys.stdin)['paths'], sep='\n')"

# 建一个转换任务（multipart 表单）
curl -X POST http://localhost:8000/api/jobs \
  -F "files=@input.pdf" \
  -F "type=pdfToPNG" \
  -F 'params={"dpi": "150"}'

# 查询任务状态与产物
curl http://localhost:8000/api/jobs -H "X-Access-Token: <令牌>"
```

> ⚠️ **公开部署务必设置 `PDFCONV_ACCESS_TOKEN`**（见下方环境变量表），
> 否则任何人都能调用你的转换服务、消耗你的磁盘。
> 需要 OpenAPI 规范里带鉴权说明的话，`/docs` 页面右上角可以直接看到。

## 两种形态

|  | 桌面版（SwiftUI） | Web 版（FastAPI + Docker） |
|---|---|---|
| 运行位置 | 本机 | 服务器 / NAS / 云主机 |
| 界面 | 原生 macOS 应用 | 浏览器（含手机） |
| 安装 | 下载 DMG | `docker compose up` |
| 离线 | ✅ 完全离线 | 需服务器在线 |
| 适合 | 个人日常使用 | 团队 / 多人共享 |

Web 版是 B/S 架构移植，转换引擎与桌面版一一对应；macOS 专属的 PDFKit 与 WebKit 分别由 PyMuPDF 与 Chromium (Playwright) 替代。Web 版同时是一个 PWA，可安装到手机桌面。

Web 版额外提供：任务队列（并发上限、SSE 实时进度、失败重试）、逐类型参数面板（DPI / 页码范围 / 压缩档位 / 水印字号 / OCR 语言预设）、缺工具时给出可复制的安装命令、**多用户账号体系**（管理员签发子账号令牌，任务按人隔离）、**产物缩略图预览**、**涂黑脱敏（真删除）**。

桌面版额外提供：**PDF / 图片预览面板**（点文件名即可预览，转换前就能确认要转的页）、**产物一键接续下一步转换**（不用下载再上传）。

> 涂黑脱敏只在 Web 版提供：PDFKit 的公开 API 没有 redaction 支持（实测 `PDFPage` / `PDFDocument` 均无相关方法），
> 桌面端用「画黑框」冒充涂黑会给出错误的安全承诺，因此不做——**脱敏必须是真删除**。
> 其余 27 种类型两端都支持，产物命名与扩展名白名单由跨端校验脚本锁定一致。

![工具箱](docs/web-toolbox.png)

### Web 版常用环境变量

| 变量 | 默认 | 说明 |
|------|------|------|
| `LLM_API_KEY` | 空 | AI 功能的服务端 Key（不设则前端本地填写）。兼容别名：`DEEPSEEK_API_KEY` |
| `LLM_BASE_URL` | `https://api.deepseek.com` | AI 端点地址（任意 OpenAI 兼容端点）。兼容别名：`DEEPSEEK_BASE_URL` |
| `LLM_MODEL` | `deepseek-chat` | 模型名。兼容别名：`DEEPSEEK_MODEL` |
| `PDFCONV_ACCESS_TOKEN` | 空 | 设置后所有 API 需携带令牌（公网部署建议开启） |
| `PDFCONV_UPLOAD_LIMIT_MB` | 100 | 单次上传大小上限 |
| `PDFCONV_MAX_CONCURRENT` | 2 | 同时执行的转换任务数 |
| `PDFCONV_JOB_TTL_HOURS` | 24 | 已结束任务保留时长（小时），0 = 不清理 |
| `PDFCONV_MAX_DISK_GB` | 5 | 产物目录磁盘配额（GB），超限返回 507 |
| `PDFCONV_TOOL_TIMEOUT` | 600 | 单个外部命令的超时（秒） |

完整 API 一览与安全加固建议见 **[web/README.md](web/README.md)**。

## 命令行与 URL Scheme

应用可以当作命令行工具用，适合脚本化与自动化流程：

```bash
# 用本应用打开文件（等价于拖到 Dock 图标 / 「打开方式 → PDF Converter」）
open -a "PDF Converter" 报告.pdf

# URL Scheme：加入输入列表
open "pdfconverter://open?path=/绝对路径/报告.pdf"

# URL Scheme：加入并直接切到指定转换类型
open "pdfconverter://convert?path=/绝对路径/报告.pdf&type=pdfToPNG"
```

> URL Scheme 的 `path` 必须是**绝对路径**且指向真实存在的文件，否则会被忽略——
> URL Scheme 可能被任意程序调用，不做校验等于开了个任意路径探针。

## 功能矩阵

| 分类 | 支持的类型 | 使用的引擎 |
|------|-----------|-----------|
| PDF → 图片 | PNG / JPEG / TIFF | Poppler（pdftoppm） |
| 图片 → PDF | PNG / JPEG → PDF | PDFKit（系统原生） |
| PDF → 文本 | 纯文本提取 | Poppler（pdftotext） |
| Office → PDF | Word / Excel / PPT | 智能降级：Microsoft Office → Apple iWork → LibreOffice |
| PDF → Office | Word / Excel | 智能降级：Microsoft Office → Apple iWork → LibreOffice |
| HTML → PDF | 网页转 PDF | WebKit（WKWebView） |
| 页面操作 | 合并 / 拆分 / 旋转 | PDFKit + qpdf |
| 页面管理 | 删除页 / 提取页 / 重排页 | PDFKit（Web 版为 PyMuPDF） |
| 优化 | PDF 压缩 | Ghostscript |
| 编辑 | 添加水印 | PDFKit |
| 安全 | 加密 / 解密 | qpdf（256-bit AES） |
| 脱敏 | 涂黑（真删除，非遮挡） | **仅 Web 版**（PyMuPDF） |
| 签名 | 可见签名 | PDFKit（Web 版为 PyMuPDF） |
| OCR | 可搜索 PDF | Tesseract |
| AI | 摘要 / 翻译 / Markdown | 任意 OpenAI 兼容端点（含本地 Ollama） |

> 💡 所有功能出错时都有清晰的错误提示 + 完整 stderr 详情。设置 → 查看日志可在 App 内查看最近 500 条日志。

> 🌐 **Web 版引擎差异**：功能与上表一致；其中 图片→PDF / 合并 / 旋转 / 水印 由 PyMuPDF 实现
> （替代 macOS 专属 PDFKit），Office 互转统一走 LibreOffice headless（服务端无 AppleScript），
> HTML→PDF 使用 Chromium (Playwright)。

## 内置工具（开箱即用）

App Bundle 与 Docker 镜像已捆绑以下 CLI 工具，**无需额外安装**：

| 工具 | 来源 | 用途 |
|------|------|------|
| `pdftoppm` / `pdftotext` | Poppler | PDF → 图片 / 文本 |
| `qpdf` | Qpdf | PDF 拆分 / 加密 / 解密 |
| `gs` | Ghostscript | PDF 压缩 |
| `tesseract` | Tesseract OCR | 图片 PDF → 可搜索 PDF |
| `tessdata/*` | Tesseract 语言包 | chi_sim / eng 等 |

下列功能**只在用户使用时才需要**，应用会自动检测并提示安装：

| 依赖 | 何时需要 | 安装方式 |
|------|---------|-----------|
| **Microsoft Office 365** | Office → PDF 转换 | 已购买则自动使用 |
| **Apple iWork**（Pages/Numbers/Keynote） | Office → PDF 转换 | 系统自带或 App Store 免费下载 |
| **LibreOffice** | 当上述两个都未安装时 | `brew install --cask libreoffice` |
| **API Key** | AI 摘要 / 翻译 / Markdown | 在「设置 → AI 服务商」中填写（本地模型不需要） |

> 💡 **Office 文档转换采用智能降级**：优先调用 Microsoft Office → 其次 Apple iWork → 最后 LibreOffice。绝大多数用户无需安装 LibreOffice。

## 性能数据

竞品普遍给性能数字（Stirling-PDF 明确强调内存占用），本项目此前是零 benchmark，
没法回答「一页几秒」「内存多少」。现在有可复现的基准测试：

```bash
Scripts/bench.sh          # 完整跑（10 页 + 100 页）
```

样本是**确定性生成**的扫描件（每页一张 150 DPI 位图、**没有文本层**）——
文本型 PDF 本来就不需要 OCR，而且会把整个字体嵌进文件让压缩比失真。
测的也是**产品真实用到的那批工具**，不是随便找个替代品：

| 基准 | 10 页 | 100 页 | 峰值内存（10 / 100 页） | 工具 |
|---|---|---|---|---|
| PDF → PNG | 2.38s | 22.62s | 69 / 80 MB | `pdftoppm` |
| 压缩（ebook 档） | 0.28s | 2.05s | 34 / 77 MB | `gs` |
| 线性化 | 0.03s | 0.04s | 5 / 6 MB | `qpdf` |
| OCR 可搜索 PDF | 15.30s | 未测¹ | 128 MB | `pdftoppm` + `tesseract` |

> 环境：GitHub Actions macOS runner（macOS 24.6 / arm64 / 3 核）。
> 耗时随页数**近似线性**（页数 ×10，耗时 ×9.5）——没有病态的拐点。
> **OCR 是绝对瓶颈**：15.30s 里光栅化只占 2.26s，逐页 Tesseract 合计 13.04s。
> ¹ OCR 默认只测 10 页样本：100 页要跑两分多钟，不适合放进每次 CI；
> 需要时用 `Scripts/bench.sh` 本地跑。
> 「压缩比 100%」不是 bug：样本是扫描件（每页一张 JPEG），Ghostscript 无从再压，
> 只是重新封装了一遍。
> CI runner 每次有几百分之几的抖动，数字看趋势别看小数点。

每次 CI 都会跑一遍并把结果存成 artifact（`benchmark`），数字变了能直接对比。

## 系统要求

| 项目 | 最低版本 | 推荐版本 |
|------|---------|-----------|
| 操作系统 | macOS 13.0 Ventura | macOS 14 Sonoma 或更新 |
| 架构 | Apple Silicon (M1/M2/M3/M4) 或 Intel | 同左 |
| 内存 | 2 GB RAM | 4 GB+ |
| 磁盘空间 | 500 MB | 1 GB（包含 OCR 语言包） |
| 网络 | 仅 AI 功能需要（可指向本地模型，完全离线） | — |

> ✅ **Release 提供 universal binary**（arm64 + x86_64），Apple Silicon 与 Intel Mac 均可直接下载使用。

## 界面语言

桌面版支持 **11 种界面语言**，在「设置 → 界面语言」中可随时切换，切换后界面文案即时刷新，无需重启：

简体中文 · 繁體中文 · English · 日本語 · 한국어 · Русский · Français · Español · Deutsch · Português · Italiano

语言偏好会保存在本地，下次启动时自动沿用；未手动选择时跟随系统语言（自动区分简繁中文）。所有文案存放于 `PDFConverter/Resources/*.lproj/Localizable.strings`，每份 125 条，欢迎提 PR 补充或修正翻译。

修改或新增翻译后，用下面的命令校验 11 个语言包的 key 集合与占位符是否一致：

```bash
python3 Scripts/verify_strings.py
```

门面页（`lang/*.js`，11 个语言包 × 111 条）是另一套独立资产，用另一个脚本校验——它会检查 key 集合与顺序、重复 key、空值、URL 与占位符一致性，以及 AI 术语（禁止 `KI` / `IA` 异写）：

```bash
python3 Scripts/verify_lang_js.py
```

Web 版（`web/static/lang/*.js`，11 个语言包 × 139 条）用另一个脚本校验：

```bash
python3 Scripts/verify_web_lang.py
```

一次校验全部三套资产（桌面端 / 门面页 / Web 版）与 Xcode 产物布局：

```bash
Scripts/verify_all.sh
```

以上脚本都以退出码 `0` 表示通过；术语口径见 [docs/TERMINOLOGY.md](docs/TERMINOLOGY.md)。

## 隐私与权限

| 功能 | 是否需要网络 |
|------|------------|
| PDF / 图片 / 文本 / OCR / Office / 页面操作 / 压缩 / 加密 | ❌ 完全离线 |
| AI 摘要 / 翻译 / Markdown | ✅ 需联网（也可指向本地模型，完全离线） |

应用本身**不会主动联网**（除 AI 功能外），也无任何遥测或数据收集。AI 功能**不上传原始 PDF**，仅发送提取的纯文本。

| 权限 | 用途 |
|------|------|
| **文件读写**（用户授权） | 选择输入 PDF / 图片，选择输出文件夹 |
| **网络出站** | 仅 AI 功能访问所选服务商（选本地模型时无出站） |
| **Keychain 访问** | 存储各服务商的 API Key（按服务商分槽存放） |
| **Helper 工具执行** | 调用 Bundle 内的 CLI（pdftoppm / qpdf 等） |

应用**未启用沙盒**（关闭沙盒是为了允许执行捆绑的 CLI 工具）。如果你对安全有顾虑，建议仅从官方 Release 下载 DMG，不要运行来历不明的版本。

## 常见问题

**Q: 下载后打开提示「无法验证开发者」？**
A: 因为应用未经过 Apple 代码签名。执行上方 `xattr -cr` 命令清除隔离标记即可。

**Q: Office 文档转换报错「未找到 LibreOffice」？**
A: 表示你的系统没装 Microsoft Office / iWork / LibreOffice 三者任何一个。安装其中之一即可。

**Q: OCR 转换结果乱码？**
A: 检查设置中的 OCR 语言参数。中文用 `chi_sim`，繁体用 `chi_tra`，英文用 `eng`，多语言用 `+` 连接（如 `chi_sim+eng`）。

**Q: AI 功能不能用？**
A: 需要在「设置 → AI 服务商」配置 API Key。DeepSeek 申请地址：https://platform.deepseek.com/api_keys
（也可以改用 OpenAI、Ollama 或任意 OpenAI 兼容端点；选本地模型时不需要 Key）

**Q: 应用启动报错或闪退？**
A: 打开「设置 → 调试日志 → 查看日志」查看最近错误，或在 macOS Console.app 中按 subsystem `com.local.pdfconverter` 过滤。

## 从源码构建

> ⚠️ **从源码运行前必须先安装 CLI 工具**。`Resources/tools/` 在仓库里只有一个 README
> 占位文件——真正的工具二进制是 CI 发布 DMG 时由 `Scripts/bundle-tools.sh` 打进 App 包的。
> 直接克隆后运行，App 内没有捆绑工具；如果本机也没有通过 Homebrew 安装，
> 启动就会提示「部分工具未安装」，PDF → 图片 / 文本、压缩、加密、OCR 等功能全部会报
> 「未找到本地工具」错误。这是预期行为，不是 Bug。

```bash
# 1. 安装开发依赖（从源码运行时必需）
brew install poppler qpdf ghostscript tesseract
# （可选）Office 文档转换需要 LibreOffice，但 OfficeAutomationEngine
# 会优先尝试系统已有的 Microsoft Office 或 Apple iWork
brew install --cask libreoffice

# 2. 打开项目
open PDFConverter.xcodeproj
# Xcode → Product → Run (Cmd+R)

# 3. 运行 Core 包单元测试
cd Packages/PDFConverterCore && swift test

# 4. 打包 DMG（本地）
./Scripts/bundle-tools.sh && ./Scripts/package-dmg.sh
```

## 项目架构

这是一个面向 **学习与二次开发** 的开源项目，设计清晰、注释详细，适合 Swift / SwiftUI 初学者阅读和理解 macOS 应用的完整架构。

```
┌──────────────────────────────────────────────────┐
│   PDFConverter（SwiftUI App 层）                   │
│   ├── App/PDFConverterApp.swift    → 应用入口       │
│   ├── Views/                      → UI 视图        │
│   ├── ViewModels/AppViewModel.swift → 核心 ViewModel │
│   ├── Services/AppWebKitEngine.swift → HTML→PDF    │
│   └── Services/AI/                → AI 集成（任意兼容端点）│
└────────────────────┬─────────────────────────────┘
                     │ import PDFConverterCore
┌────────────────────▼─────────────────────────────┐
│   PDFConverterCore（Swift Package 核心层）          │
│   ├── Protocols/ConversionEngine.swift → 引擎协议  │
│   ├── Models/      → 数据模型（类型/任务/参数）      │
│   ├── Services/    → 注册表/编排器/工具定位/进程执行  │
│   └── Engines/     → 各 CLI 引擎实现               │
└────────────────────┬─────────────────────────────┘
                     │ Process / PDFKit
┌────────────────────▼─────────────────────────────┐
│   系统工具层                                       │
│   PDFKit（macOS 原生）+ CLI 工具（Poppler 等）       │
└──────────────────────────────────────────────────┘
```

**核心抽象是可插拔引擎**：新增一种转换功能，只需实现一个 `ConversionEngine` 并注册到 `EngineRegistry`，无需改动现有代码。

### 代码导航（初学者指南）

| 步骤 | 文件 | 学习目标 |
|------|------|---------|
| 1 | `Packages/PDFConverterCore/.../ConversionType.swift` | 理解转换类型与分类的枚举设计 |
| 2 | `Packages/PDFConverterCore/.../ConversionEngine.swift` | 理解核心协议：Context、Result、Error |
| 3 | `Packages/PDFConverterCore/.../EngineRegistry.swift` | 理解依赖注入与引擎注册 |
| 4 | `Packages/PDFConverterCore/.../JobOrchestrator.swift` | 理解 Actor 任务调度模式 |
| 5 | 任选一个 Engine（如 `PDFKitEngine.swift`） | 理解引擎的具体实现 |
| 6 | `PDFConverter/ViewModels/AppViewModel.swift` | 理解 MVVM 模式与 UI 状态管理 |
| 7 | `PDFConverter/Views/ContentView.swift` | 理解 SwiftUI 导航布局 |
| 8 | `PDFConverter/Services/AI/AppLLMEngine.swift` | 理解 AI 集成流程（文本提取→API→输出） |

所有源代码均包含详细的中文注释。完整的数据流图、关键路径详解与 6 项核心设计思想，见 **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**。

### 分发

推送 `v*` 格式的 Git 标签即可触发 GitHub Actions 自动构建并上传 DMG：

```bash
git tag v0.6.0
git push origin v0.6.0
```

构建流程：安装 Homebrew 依赖 → 打包 CLI 工具 → `xcodebuild build` → 提取 `.app` → 生成 `.dmg` → 上传到 Release。工作流定义在 [.github/workflows/release.yml](.github/workflows/release.yml)。

## 文档

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — 完整架构、数据流与设计思想
- [docs/TERMINOLOGY.md](docs/TERMINOLOGY.md) — 跨版本术语基线（桌面版与 Web 版共用对照表）
- [docs/RELEASING.md](docs/RELEASING.md) — **发版流程**：CI 构建、校验和与 cask 自动更新
- [CONTRIBUTING.md](CONTRIBUTING.md) — **参与贡献**：环境准备、代码风格、提交前自查清单
- [web/README.md](web/README.md) — Web 版完整 API 一览与安全加固建议
- [CHANGELOG.md](CHANGELOG.md) — 版本更新日志

### 代码风格

仓库配置了 `.editorconfig`（编辑器基础行为）、`.swiftlint.yml`（Swift）与
`ruff.toml`（Python）。本地运行：

```bash
swiftlint lint --fix        # Swift（brew install swiftlint）
cd web && ruff check --fix   # Python（pip install ruff）
```

## 反馈

遇到转换失败、想提新功能或报告 Bug，欢迎开 Issue：

- [Bug 报告](https://github.com/blackjaxx/PDFConverter/issues/new?template=bug-report.md)
- [功能建议](https://github.com/blackjaxx/PDFConverter/issues/new?template=feature-request.md)

## 许可证

本项目采用 [MIT License](LICENSE) 发布，供学习、研究与二次开发使用。

捆绑的 Poppler、qpdf、Ghostscript、Tesseract 等第三方工具请遵循其各自的开源协议。LibreOffice 不包含在 DMG 中；Office 转换引擎会优先尝试系统已有的 Microsoft Office 或 Apple iWork，仅当两者都不可用时才提示安装 LibreOffice。
