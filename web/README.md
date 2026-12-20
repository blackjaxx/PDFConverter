# PDF Converter Web

macOS 桌面版 [PDFConverter](../README.md) 的 **B/S 架构移植版**：浏览器上传 → 服务器转换 → 下载结果。
转换引擎与桌面版一一对应（Poppler / qpdf / Ghostscript / Tesseract / LibreOffice / AI），
桌面版 PDFKit 引擎的功能（合并/旋转/水印/图片→PDF）由纯 Python 的 PyMuPDF 实现。

## 快速开始

### 方式一：Docker（推荐，一键起、工具全内置）

```bash
cd web
docker compose up -d --build
# 浏览器打开 http://localhost:8000
```

如需 AI 功能：`LLM_API_KEY=sk-xxx docker compose up -d --build`

> AI 走 **OpenAI 兼容协议**，因此可以指向任意兼容端点：
> ```bash
> # DeepSeek（默认）
> LLM_BASE_URL=https://api.deepseek.com LLM_MODEL=deepseek-chat
> # OpenAI
> LLM_BASE_URL=https://api.openai.com LLM_MODEL=gpt-4o-mini
> # 本地 Ollama（完全离线，不需要 Key）
> LLM_BASE_URL=http://localhost:11434 LLM_MODEL=qwen2.5:7b
> ```
> 旧的 `DEEPSEEK_*` 变量名仍然可用，作为兼容别名。

### 方式二：本地运行（开发）

```bash
cd web
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 转换工具（按需安装，缺哪个功能就少哪个，页面会显示红点）
brew install poppler qpdf ghostscript tesseract          # macOS
# apt install poppler-utils qpdf ghostscript tesseract-ocr libreoffice   # Debian/Ubuntu
brew install --cask libreoffice

uvicorn app.main:app --port 8000
# 或使用开发启动器（SIGUSR1 可转储协程任务栈，便于排查卡住的任务）
python run.py --port 8000
```

## 界面语言（11 语种）

Web 版界面支持 11 种语言，可在页面顶部工具栏的下拉框随时切换，**不刷新页面**即时生效：

简体中文 · 繁體中文 · English · 日本語 · 한국어 · Русский · Français · Español · Deutsch · Português · Italiano

- **语言优先级**：URL 参数 `?lang=en` > `localStorage`（`pdfconverter.lang`） > 默认简体中文
- 切换后同步更新 `<html lang>`、`document.title` 与 manifest 的 `lang`；URL 用 `history.replaceState` 改写，链接可直接分享
- 语言包为纯静态 JS，位于 `static/lang/`：`index.js`（清单 + 加载器）+ 11 个 `<code>.js`（各 139 个语义化英文 key）
- 文案基线见 [`../docs/TERMINOLOGY.md`](../docs/TERMINOLOGY.md)，与桌面版 `.strings` 保持同一套术语（`AI` 等保留词逐字保留）
- **服务端保持语言无关**：`/api/types` 只返回 `nameKey` / `labelKey` 等 key 与中文原文，翻译全部在前端完成；
  语言包未加载时前端回退到后端原文，界面依然可用
- 校验：`python3 Scripts/verify_web_lang.py`（key 集合 / 占位符 / 中文残留 / AI 术语）
- 重新生成语言包：`python3 Scripts/gen_web_lang.py`

## PWA：安装到手机桌面

Web 版同时是一个可安装的 PWA（manifest + Service Worker）：

- **Android Chrome**：访问后自动弹出安装提示，或点侧边栏「📲 安装到手机桌面」；
  安装后桌面出现独立图标、全屏 standalone 运行、应用外壳可离线打开（转换需联网）
- **iOS Safari**：分享 → 「添加到主屏幕」（apple-touch-icon 已内置）
- **要求安全上下文**：HTTPS 或 localhost。局域网 IP + HTTP 访问功能完整但 Chrome 不提供安装入口
- SW 缓存策略：页面网络优先（断网回退缓存的壳）、静态资源缓存优先、**语言包 `lang/*.js` 网络优先**（保证能取到新版文案，离线回退缓存）、
  `/api/*` 一律直通

## Windows 上使用

**作为客户端**：B/S 架构与操作系统无关——服务器跑在任何地方（Linux / macOS / NAS / 云主机），
Windows 上用浏览器打开服务地址即可，无需安装任何东西。

**把服务端跑在 Windows 上**（不装 Docker 时的原生方案）：

1. 安装 Python 3.10+，`pip install -r requirements.txt`
2. 安装转换工具（服务会自动识别 PATH 与常见安装目录，Windows 上的 `gswin64c` 也能识别）：
   - Poppler：[poppler-windows release](https://github.com/oschwartz10612/poppler-windows/releases) 解压后把 `bin` 加入 PATH
   - qpdf：[官网下载](https://qpdf.readthedocs.io/en/stable/installation.html)
   - Ghostscript：[官网安装包](https://www.ghostscript.com/download.html)
   - Tesseract：[UB-Mannheim 安装包](https://github.com/UB-Mannheim/tesseract/wiki)（勾选中文语言包）
   - LibreOffice：[官网安装](https://www.libreoffice.org/download/)
3. `python run.py --port 8000`（局域网访问加 `--host 0.0.0.0`）

也可以直接用 **Docker Desktop / WSL2** 跑镜像，效果与 Linux 相同。

## 安卓客户端（PWA 安装到桌面）

Web 版本身就是**可安装的 PWA**——安卓 Chrome 访问后会提示「安装应用」，或点侧边栏
「📲 安装到手机桌面」按钮。安装后桌面出现独立图标、全屏运行（无浏览器地址栏）、
断网时仍能打开界面（转换需联网）。iOS 上通过 Safari「分享 → 添加到主屏幕」获得同样体验。

实现：`static/manifest.webmanifest`（图标 192/512 + maskable、standalone 显示模式）
+ `static/sw.js`（应用外壳缓存：页面与静态资源离线可用，API 一律直通网络不缓存）。

> ⚠️ PWA 安装要求安全上下文（HTTPS 或 localhost）。局域网 IP + HTTP 访问时功能完整，
> 但 Chrome 不提供安装入口——公网部署请套 HTTPS。

## 浏览器兼容性

| 浏览器 | 支持情况 |
|--------|---------|
| Chrome / Edge 80+ | ✅ 实测通过 |
| Safari 15.4+（macOS 12.3+ / iOS 15.4） | ✅ 实测通过（WebKit） |
| Firefox 90+ | ✅ 代码全兼容（标准 HTML/CSS/JS，无框架依赖） |
| IE | ❌ 不支持 |

细节说明：
- **客户端零依赖**：纯标准 HTML/CSS/JS 单页，无框架、无构建产物
- **局域网 HTTP 访问兼容**：非 HTTPS 环境下剪贴板 API 不可用，已自动降级为 execCommand 方案（复制安装命令等均可用）
- **旧浏览器降级**：不支持 `<dialog>` 的旧版浏览器（如 Safari < 15.4）自动降级为 open 属性弹层
- 手机端（iOS / Android 浏览器）已有专门的 ≤720px 响应式布局

## 功能对照（与桌面版）

| 功能 | 引擎 | 说明 |
|---|---|---|
| PDF → PNG / JPEG / TIFF | Poppler | 支持 DPI / 页码范围 / JPEG 质量 |
| PNG / JPEG → PDF | PyMuPDF | 多图合一，按文件名排序 |
| PDF → 文本 | Poppler | 支持页码范围 |
| Word / Excel / PPT → PDF | LibreOffice headless | 独立 profile，防并发锁冲突 |
| PDF → Word / Excel | LibreOffice headless | |
| 压缩 PDF | Ghostscript | screen / ebook / printer / prepress |
| 合并 / 旋转 / 水印 | PyMuPDF | 旋转为无损 /Rotate（对齐桌面版 v0.5.1 修复） |
| 拆分 / 加密 / 解密 | qpdf | AES-256 |
| OCR 可搜索 PDF | Poppler + Tesseract | 先光栅化再逐页 OCR，支持 chi_sim+eng |
| HTML → PDF | Playwright (Chromium) | 需 `pip install playwright && playwright install chromium`（Docker 镜像未内置） |
| AI 摘要 / 翻译 / Markdown | 任意 OpenAI 兼容端点 | Key 来自环境变量或浏览器 localStorage；本地模型不需要 Key |

## 环境变量

| 变量 | 默认 | 说明 |
|---|---|---|
| `PDFCONV_DATA_DIR` | `./data` | 任务与输出文件的存储目录 |
| `PDFCONV_UPLOAD_LIMIT_MB` | `100` | 单次上传总大小上限 |
| `PDFCONV_MAX_CONCURRENT` | `2` | 同时执行的转换任务数 |
| `PDFCONV_ACCESS_TOKEN` | 空 | 设置后所有 API 需携带 `X-Access-Token` 头（公网部署建议开启） |
| `PDFCONV_JOB_TTL_HOURS` | `24` | 已结束任务的保留时长（小时），`0` 表示不自动清理 |
| `PDFCONV_MAX_DISK_GB` | `5` | 输出目录磁盘配额（GB），超限时拒绝新任务；`0` 表示不限制 |
| `PDFCONV_CLEANUP_INTERVAL` | `600` | 清理任务的检查间隔（秒） |
| `PDFCONV_TOOL_TIMEOUT` | `600` | 单个外部命令的超时（秒） |
| `LLM_API_KEY` | 空 | 服务端 AI Key（设置后前端无需再填）。兼容别名：`DEEPSEEK_API_KEY` |
| `LLM_BASE_URL` | `https://api.deepseek.com` | AI 端点（任意 OpenAI 兼容端点）。兼容别名：`DEEPSEEK_BASE_URL` |
| `LLM_MODEL` | `deepseek-chat` | 模型名。兼容别名：`DEEPSEEK_MODEL` |

> **长跑部署提示**：任务与产物此前只增不减，`data/` 会无限膨胀直到写满磁盘。
> 现在默认 24 小时后自动清理已结束任务，且输出目录超过 5 GB 时新任务会返回
> `507 Insufficient Storage`。请按实际情况调整 `PDFCONV_JOB_TTL_HOURS` 与
> `PDFCONV_MAX_DISK_GB`；也可用 `GET /api/storage` 查看当前占用。

## API 一览

> 📖 **交互式文档**：FastAPI 自带，容器起来就能直接试调——
> `/docs`（Swagger UI，可视化调接口）、`/redoc`（更适合阅读）、
> `/openapi.json`（OpenAPI 规范，机器可读，给别的工具用）。
> 导出规范看看有哪些接口：
> ```bash
> curl -s http://localhost:8000/openapi.json \
>   | python3 -c "import json,sys; print(*json.load(sys.stdin)['paths'], sep='\n')"
> ```

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/types` | 转换类型目录（含可用性与参数描述符） |
| GET | `/api/tools` | CLI 工具可用性报告 |
| POST | `/api/jobs` | 提交任务（multipart：`type` + `params`(JSON) + `files[]`） |
| GET | `/api/jobs` | 任务快照（按创建时间倒序） |
| GET | `/api/jobs/{id}` | 单个任务 |
| GET | `/api/events` | SSE 实时任务流（15s 心跳） |
| GET | `/api/manifest.webmanifest` | PWA manifest（可选 `?lang=` 指定语言，默认 zh-CN） |
| GET | `/api/jobs/{id}/files/{name}` | 下载输出文件（需令牌头） |
| GET | `/api/jobs/{id}/files/{name}/ticketed` | 签发一次性下载票据（5 分钟有效） |
| GET | `/api/download/{ticket}` | 凭票据下载（无需令牌头） |
| GET | `/api/storage` | 磁盘占用与配额状态 |
| DELETE | `/api/jobs/{id}` | 移除任务（同时删除其文件） |
| POST | `/api/jobs/{id}/retry` | 以原参数重试 |
| POST | `/api/jobs/clear-completed` / `clear-all` | 批量清理 |

> **访问令牌**：设置 `PDFCONV_ACCESS_TOKEN` 后，除 `/api/download/{ticket}` 外的
> 所有 `/api/*` 请求都需携带 `X-Access-Token` 头。
> ⚠️ `?token=` 查询参数**不再被接受**（URL 会进 access log 与浏览器历史）。

## 多用户账号体系

设置 `PDFCONV_ACCESS_TOKEN`（主令牌）后，可由管理员签发子账号令牌。
每个用户有独立令牌，**任务按人隔离**：普通用户只看得到自己的任务，
越权访问返回 404（不用 403，避免泄露「这个任务确实存在」）。

```bash
# 1) 管理员签发一个新用户（令牌只返回这一次，服务端只存哈希）
curl -X POST http://localhost:8000/api/users \
  -H "X-Access-Token: $PDFCONV_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "张三"}'
# → {"name": "张三", "token": "…", "note": "令牌仅显示这一次，请立即保存"}

# 2) 子账号用该令牌访问，只会看到自己的任务
curl http://localhost:8000/api/jobs -H "X-Access-Token: <子账号令牌>"

# 3) 撤销某个用户
curl -X DELETE http://localhost:8000/api/users/<令牌> \
  -H "X-Access-Token: $PDFCONV_ACCESS_TOKEN"

# 4) 查看当前身份
curl http://localhost:8000/api/me -H "X-Access-Token: <任意有效令牌>"
```

| 端点 | 说明 |
|---|---|
| `GET /api/me` | 当前身份（admin / user / anonymous） |
| `GET /api/users` | 用户列表（仅管理员） |
| `POST /api/users` | 签发新用户令牌（仅管理员） |
| `DELETE /api/users/{token}` | 撤销用户令牌（仅管理员） |

> 未设置 `PDFCONV_ACCESS_TOKEN` 时，行为与从前完全一致：匿名访问、不做任务隔离，
> 个人自建场景不必多一步配置。

## 安全提示

### 已内置的防护

| 机制 | 说明 |
|---|---|
| 访问令牌 | 设置 `PDFCONV_ACCESS_TOKEN` 后所有 `/api/*` 需带 `X-Access-Token` 头；用常量时间比较防时序侧信道 |
| 下载票据 | 下载走 5 分钟有效的一次性票据，避免把令牌写进 URL |
| CSP | `default-src 'self'`，禁止外部脚本、eval、`object-src 'none'`、`frame-ancestors 'none'` |
| 其他响应头 | `X-Content-Type-Options: nosniff`、`X-Frame-Options: DENY`、`Referrer-Policy: no-referrer` |
| 磁盘配额 | 输出目录超 `PDFCONV_MAX_DISK_GB` 时拒绝新任务（返回 507） |
| 任务 TTL | 已结束任务超 `PDFCONV_JOB_TTL_HOURS` 自动清理 |
| 子进程超时 | 单个 CLI 命令最多跑 `PDFCONV_TOOL_TIMEOUT` 秒 |

### 部署建议

- **公网部署务必设置 `PDFCONV_ACCESS_TOKEN`**，并置于反向代理（HTTPS）之后。
  未设置时服务**完全开放**，启动日志会打印醒目告警。
- 服务会处理任意上传文件，CLI 工具历史上有过解析漏洞 CVE；请勿在无隔离的主机上对不可信用户开放。更严格的场景建议给容器加 `read_only`、限制 CPU/内存，或使用 gVisor 等沙箱运行时。
- 输出文件默认保留 24 小时（`PDFCONV_JOB_TTL_HOURS`），可按需调整。
- 用 `GET /api/storage` 查看当前磁盘占用与配额状态。

### 关于 API Key

AI 功能需要 DeepSeek API Key。Web 版有两种提供方式：

1. **服务端环境变量 `DEEPSEEK_API_KEY`**（推荐）——Key 不经过浏览器，所有用户共用。
2. **前端输入**——Key 存在浏览器 `localStorage`，提交 AI 任务时随请求发给本服务。

第二种方式下，Key 会以**明文**在网络上传输（HTTP 下更是完全暴露），且理论上可被 XSS 读取。
因此：

- 务必使用 **HTTPS**；
- 服务端已配置 CSP 限制脚本来源，作为 XSS 的缓解；
- 界面在 Key 输入框里也会明确提示这一点。

更严格的做法是只用服务端环境变量，不让前端接触 Key。
