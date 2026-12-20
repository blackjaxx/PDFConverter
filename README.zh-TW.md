**🌐 文件語言**

<div>
<a href="README.md" title="简体中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">简体中文</a>
<span title="繁體中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #0071e3; border-radius:12px; font-size:12px; font-weight:700; line-height:18px; color:#ffffff; background-color:#0071e3;">繁體中文</span>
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
> **⚠️ 正在使用 v0.6.0 或更早版本？請立即升級到 v0.6.1**
>
> v0.5.2 的 DMG 存在打包缺陷：內建的 CLI 工具因動態程式庫路徑錯誤而無法啟動，
> 導致 **PDF 轉圖片、轉文字、OCR、壓縮等功能全部無法使用**（僅合併/拆分/加密可用）。
> v0.6.0 已修正此問題。
>
> [⬇️ 下載 v0.6.1](https://github.com/blackjaxx/PDFConverter/releases/latest)

**雙形態 PDF 轉換器：原生 macOS 桌面版 + Web 版，27 種轉換類型（Web 版 28 種），可離線使用。**

把 PDF 拖曳進來，即可匯出圖片、文字、Word、Excel、可搜尋的 PDF、Markdown——桌面版全程不需連網。

![應用程式圖示](docs/app-icon-preview.png)

![Web 版介面](docs/web-ui.png)

[![macOS](https://img.shields.io/badge/macOS-13%2B-0071e3?style=flat)](https://www.apple.com/macos/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/blackjaxx/PDFConverter?style=flat)](https://github.com/blackjaxx/PDFConverter/stargazers)
[![Release](https://img.shields.io/github/v/release/blackjaxx/PDFConverter?label=Release&color=blue)](https://github.com/blackjaxx/PDFConverter/releases)

## 快速開始

**桌面版（macOS 13+）**：從 [Releases](https://github.com/blackjaxx/PDFConverter/releases) 下載 `.dmg`，拖曳到 `Applications`，然後：

```bash
xattr -cr /Applications/PDFConverter.app   # 清除未簽署應用程式的隔離標記
```

**Web 版（任意系統，一行命令）**：

```bash
cd web && docker compose up -d --build
# 瀏覽器開啟 http://localhost:8000
```

Docker 映像檔已內建 Poppler / qpdf / Ghostscript / Tesseract / LibreOffice，開箱即用。專案頁面：<https://blackjaxx.github.io/PDFConverter/>

<details>
<summary><b>💡 鏡像體積：完整版 vs 精簡版</b></summary>

完整鏡像把 LibreOffice 與 Chromium 都打進去，好覆蓋 Office 互轉與 HTML → PDF。只需要處理 PDF 的話，用精簡鏡像：

```bash
cd web && PDFCONV_DOCKERFILE=Dockerfile.slim docker compose up -d --build
```

| 鏡像 | 體積 | 覆蓋能力 |
|---|---|---|
| `web/Dockerfile` | 972 MB | 全部 27 種轉換類型 |
| `web/Dockerfile.slim` | 323 MB | 少 Office 互轉與 HTML → PDF |

省下 649 MB（體積數字由 CI 實測）。精簡鏡像不需要任何額外設定：介面會自動隱藏用不到的類型（缺工具的類型本來就不顯示）。

</details>

### Web 版 API

FastAPI 自帶互動式文件，容器起來就能直接調：

| 端點 | 內容 |
|---|---|
| `http://localhost:8000/docs` | Swagger UI，可直接試調每個介面 |
| `http://localhost:8000/redoc` | ReDoc（更適合閱讀） |
| `http://localhost:8000/openapi.json` | OpenAPI 規範（機器可讀，給其他工具用） |

```bash
# 匯出規範，看看有哪些介面
curl -s http://localhost:8000/openapi.json | python3 -c "import json,sys; print(*json.load(sys.stdin)['paths'], sep='\n')"

# 建一個轉換任務（multipart 表單）
curl -X POST http://localhost:8000/api/jobs \
  -F "files=@input.pdf" \
  -F "type=pdfToPNG" \
  -F 'params={"dpi": "150"}'

# 查詢任務狀態與產物
curl http://localhost:8000/api/jobs -H "X-Access-Token: <token>"
```

> ⚠️ **公開部署務必設定 PDFCONV_ACCESS_TOKEN，否則任何人都能呼叫你的轉換服務、消耗你的磁碟。**

## 兩種形態

|  | 桌面版（SwiftUI） | Web 版（FastAPI + Docker） |
|---|---|---|
| 執行位置 | 本機 | 伺服器 / NAS / 雲端主機 |
| 介面 | 原生 macOS 應用程式 | 瀏覽器（含手機） |
| 安裝 | 下載 DMG | `docker compose up` |
| 離線 | ✅ 完全離線 | 需要伺服器在線 |
| 適合 | 個人日常使用 | 團隊 / 多人共用 |

Web 版是 B/S 架構的移植版本，轉換引擎與桌面版一一對應；macOS 專屬的 PDFKit 與 WebKit 則分別由 PyMuPDF 與 Chromium (Playwright) 取代。Web 版同時也是 PWA，可安裝到手機桌面。

Web 版額外提供：任務佇列（並行上限、SSE 即時進度、失敗重試）、各類型參數面板（DPI / 頁碼範圍 / 壓縮等級 / 浮水印字級 / OCR 語言預設）、缺少工具時提供可複製的安裝指令、存取權杖驗證。

![工具箱](docs/web-toolbox.png)

### Web 版常用環境變數

| 變數 | 預設 | 說明 |
|------|------|------|
| `DEEPSEEK_API_KEY` | 空 | AI 功能的伺服器端 Key（未設定則在前端本機填寫） |
| `PDFCONV_ACCESS_TOKEN` | 空 | 設定後所有 API 都必須攜帶權杖（部署於公網時建議啟用） |
| `PDFCONV_UPLOAD_LIMIT_MB` | 100 | 單次上傳大小上限 |
| `PDFCONV_MAX_CONCURRENT` | 2 | 同時執行的轉換工作數量 |

完整 API 一覽與安全強化建議請見 **[web/README.md](web/README.md)**。

## 功能矩陣

| 分類 | 支援的類型 | 使用的引擎 |
|------|-----------|-----------|
| PDF → 圖片 | PNG / JPEG / TIFF | Poppler（pdftoppm） |
| 圖片 → PDF | PNG / JPEG → PDF | PDFKit（系統原生） |
| PDF → 文字 | 純文字擷取 | Poppler（pdftotext） |
| Office → PDF | Word / Excel / PPT | 智慧型降級：Microsoft Office → Apple iWork → LibreOffice |
| PDF → Office | Word / Excel | 智慧型降級：Microsoft Office → Apple iWork → LibreOffice |
| HTML → PDF | 網頁轉 PDF | WebKit（WKWebView） |
| 頁面操作 | 合併 / 拆分 / 旋轉 | PDFKit + qpdf |
| 最佳化 | PDF 壓縮 | Ghostscript |
| 編輯 | 加入浮水印 | PDFKit |
| 安全 | 加密 / 解密 | qpdf（256-bit AES） |
| OCR | 可搜尋的 PDF | Tesseract |
| AI | 摘要 / 翻譯 / Markdown | DeepSeek Chat API |

> 💡 所有功能發生錯誤時都會顯示清楚錯誤訊息 + 完整 stderr 詳情。設定 → 檢視日誌可在 App 內查看最近 500 筆日誌。

> 🌐 **Web 版引擎差異**：功能與上表相同；其中 圖片→PDF / 合併 / 旋轉 / 浮水印 由 PyMuPDF 實作
> （取代 macOS 專屬的 PDFKit），Office 互轉一律使用 LibreOffice headless（伺服器端沒有 AppleScript），
> HTML→PDF 使用 Chromium (Playwright)。

## 內建工具（開箱即用）

App Bundle 與 Docker 映像檔已隨附下列 CLI 工具，**無需額外安裝**：

| 工具 | 來源 | 用途 |
|------|------|------|
| `pdftoppm` / `pdftotext` | Poppler | PDF → 圖片 / 文字 |
| `qpdf` | Qpdf | PDF 拆分 / 加密 / 解密 |
| `gs` | Ghostscript | PDF 壓縮 |
| `tesseract` | Tesseract OCR | 圖片 PDF → 可搜尋的 PDF |
| `tessdata/*` | Tesseract 語言套件 | chi_sim / eng 等 |

下列功能**僅在使用者使用時才需要**，應用程式會自動偵測並提示安裝：

| 相依性 | 何時需要 | 安裝方式 |
|------|---------|-----------|
| **Microsoft Office 365** | Office → PDF 轉換 | 已購買則自動使用 |
| **Apple iWork**（Pages/Numbers/Keynote） | Office → PDF 轉換 | 系統內建或從 App Store 免費下載 |
| **LibreOffice** | 上述兩者都未安裝時 | `brew install --cask libreoffice` |
| **DeepSeek API Key** | AI 摘要 / 翻譯 / Markdown | 於「設定 → DeepSeek」中填寫 |

> 💡 **Office 文件轉換採用智慧型降級**：優先呼叫 Microsoft Office → 其次 Apple iWork → 最後 LibreOffice。絕大多數使用者無需安裝 LibreOffice。

## 效能數據

競品普遍給效能數字，本專案此前是零 benchmark，沒辦法回答「一頁幾秒」「記憶體多少」。現在有可重現的基準測試：

```bash
Scripts/bench.sh          # 完整跑（10 頁 + 100 頁）
```

| 基準 | 10 頁 | 100 頁 | 峰值記憶體（10 / 100 頁） | 工具 |
|---|---|---|---|---|
| PDF → PNG | 2.38s | 22.62s | 69 / 80 MB | `pdftoppm` |
| 壓縮（ebook 檔） | 0.28s | 2.05s | 34 / 77 MB | `gs` |
| 線性化 | 0.03s | 0.04s | 5 / 6 MB | `qpdf` |
| OCR 可搜尋 PDF | 15.30s | 未測¹ | 128 MB | `pdftoppm` + `tesseract` |

> 環境：GitHub Actions macOS runner（macOS 24.6 / arm64 / 3 核）。耗時隨頁數近似線性（頁數 ×10，耗時 ×9.5）。
> **OCR 是絕對瓶頸**：15.30s 裡光柵化只占 2.26s，逐頁 Tesseract 合計 13.04s。
> ¹ OCR 預設只測 10 頁樣本：100 頁要跑兩分多鐘，不適合放進每次 CI。
> 「壓縮比 100%」不是 bug：樣本是掃描件（每頁一張 JPEG），Ghostscript 無從再壓。每次 CI 都會跑一遍並把結果存成 artifact，數字變了能直接對比。

## 介面語言

修改或新增翻譯後，用下面的指令校驗 11 個語言包的 key 集合與佔位符是否一致：

```bash
python3 Scripts/verify_strings.py
```

說明頁（`lang/*.js`，11 個語言包 × 111 條）是另一套獨立資產，用另一個腳本校驗——它會檢查 key 集合與順序、重複 key、空值、URL 與佔位符一致性，以及 `AI` 術語（禁止 `KI` / `IA` 異寫）：

```bash
python3 Scripts/verify_lang_js.py
```

Web 版（`web/static/lang/*.js`，11 個語言包 × 139 條）用第三個腳本：

```bash
python3 Scripts/verify_web_lang.py
```

一次校驗全部三套資產（桌面版 / 說明頁 / Web 版）與 Xcode 產物版面配置：

```bash
Scripts/verify_all.sh
```

以上腳本都以退出碼 `0` 表示通過；術語口徑見 [docs/TERMINOLOGY.md](docs/TERMINOLOGY.md)。

桌面版支援 **11 種介面語言**，在「設定 → 介面語言」中可隨時切換，切換後介面文案即時更新，無需重新啟動：

简体中文 · 繁體中文 · English · 日本語 · 한국어 · Русский · Français · Español · Deutsch · Português · Italiano

語言偏好會儲存在本機，下次啟動時自動沿用；未手動選擇時跟隨系統語言（自動區分簡繁中文）。所有文案存放於 `PDFConverter/Resources/*.lproj/Localizable.strings`，每份 125 條，歡迎提 PR 補充或修正翻譯。

## 系統需求

| 項目 | 最低版本 | 建議版本 |
|------|---------|-----------|
| 作業系統 | macOS 13.0 Ventura | macOS 14 Sonoma 或更新版本 |
| 架構 | Apple Silicon (M1/M2/M3/M4) | 同左 |
| 記憶體 | 2 GB RAM | 4 GB+ |
| 磁碟空間 | 500 MB | 1 GB（包含 OCR 語言套件） |
| 網路 | 僅 AI 功能需要（DeepSeek API） | — |

> ⚠️ **目前的 Release 僅支援 Apple Silicon (arm64)**。Intel Mac 使用者需要在本機建置（見下方「從原始碼建置」）。

## 隱私權與權限

| 功能 | 是否需要網路 |
|------|------------|
| PDF / 圖片 / 文字 / OCR / Office / 頁面操作 / 壓縮 / 加密 | ❌ 完全離線 |
| AI 摘要 / 翻譯 / Markdown | ✅ 需要連網（呼叫 DeepSeek API） |

應用程式本身**不會主動連網**（AI 功能除外），也完全沒有遙測或資料收集。AI 功能**不會上傳原始 PDF**，僅會傳送擷取到的純文字。

| 權限 | 用途 |
|------|------|
| **檔案讀寫**（使用者授權） | 選擇輸入的 PDF / 圖片、選擇輸出資料夾 |
| **對外網路連線** | 僅 AI 功能存取 DeepSeek API |
| **Keychain 存取** | 儲存 DeepSeek API Key |
| **Helper 工具執行** | 呼叫 Bundle 內的 CLI（pdftoppm / qpdf 等） |

應用程式**未啟用沙盒**（關閉沙盒是為了允許執行隨附的 CLI 工具）。如果你對安全有所顧慮，建議只從官方 Release 下載 DMG，不要執行來源不明的版本。

## 常見問題

**Q: 下載後開啟時顯示「無法驗證開發者」？**
A: 因為應用程式未經 Apple 程式碼簽署。執行上方的 `xattr -cr` 指令清除隔離標記即可。

**Q: Office 文件轉換出現「找不到 LibreOffice」錯誤？**
A: 表示你的系統沒有安裝 Microsoft Office / iWork / LibreOffice 之中的任何一個。安裝其中之一即可。

**Q: OCR 轉換結果出現亂碼？**
A: 檢查設定中的 OCR 語言參數。中文用 `chi_sim`，繁體用 `chi_tra`，英文用 `eng`，多語言以 `+` 連接（例如 `chi_sim+eng`）。

**Q: AI 功能無法使用？**
A: 需要在「設定 → DeepSeek」設定 API Key。申請網址：https://platform.deepseek.com/api_keys

**Q: 應用程式啟動時報錯或閃退？**
A: 開啟「設定 → 偵錯日誌 → 檢視日誌」查看最近的錯誤，或在 macOS Console.app 中以 subsystem `com.local.pdfconverter` 篩選。

## 從原始碼建置

> ⚠️ **從原始碼執行前必須先安裝 CLI 工具**。`Resources/tools/` 在儲存庫中只有一個 README
> 佔位檔——真正的工具執行檔是 CI 發布 DMG 時由 `Scripts/bundle-tools.sh` 放進 App 套件的。
> 直接複製後執行，App 內並未隨附工具；若本機也沒有透過 Homebrew 安裝，
> 啟動時就會提示「部分工具未安裝」，PDF → 圖片 / 文字、壓縮、加密、OCR 等功能全部都會出現
> 「找不到本機工具」錯誤。這是預期行為，不是 Bug。

```bash
# 1. 安裝開發相依套件（從原始碼執行時必需）
brew install poppler qpdf ghostscript tesseract
# （選用）Office 轉換需要 LibreOffice，但 OfficeAutomationEngine 會
# 優先試用系統既有的 Microsoft Office 或 Apple iWork
brew install --cask libreoffice

# 2. 開啟專案
open PDFConverter.xcodeproj
# Xcode → Product → Run (Cmd+R)

# 3. 執行 Core 套件的單元測試
cd Packages/PDFConverterCore && swift test

# 4. 封裝 DMG（本機）
./Scripts/bundle-tools.sh && ./Scripts/package-dmg.sh
```

## 專案架構

這是一個面向 **學習與二次開發** 的開源專案，設計清晰、註解詳盡，適合 Swift / SwiftUI 初學者閱讀並理解 macOS 應用程式的完整架構。

```
**分層架構**：SwiftUI 應用程式層（`PDFConverter`）之下是 Swift Package 核心（`PDFConverterCore`），負責驅動 CLI 工具與系統 PDFKit 框架。完整架構圖見 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)。
```

**核心抽象是可插拔引擎**：新增一種轉換功能，只需實作一個 `ConversionEngine` 並註冊到 `EngineRegistry`，無需變動現有程式碼。

### 程式碼導覽（初學者指南）

| 步驟 | 檔案 | 學習目標 |
|------|------|---------|
| 1 | `Packages/PDFConverterCore/.../ConversionType.swift` | 理解轉換類型與分類的列舉設計 |
| 2 | `Packages/PDFConverterCore/.../ConversionEngine.swift` | 理解核心協定：Context、Result、Error |
| 3 | `Packages/PDFConverterCore/.../EngineRegistry.swift` | 理解相依性注入與引擎註冊 |
| 4 | `Packages/PDFConverterCore/.../JobOrchestrator.swift` | 理解 Actor 工作排程模式 |
| 5 | 任選一個 Engine（例如 `PDFKitEngine.swift`） | 理解引擎的具體實作 |
| 6 | `PDFConverter/ViewModels/AppViewModel.swift` | 理解 MVVM 模式與 UI 狀態管理 |
| 7 | `PDFConverter/Views/ContentView.swift` | 理解 SwiftUI 導覽版面配置 |
| 8 | `PDFConverter/Services/AI/AppLLMEngine.swift` | 理解 AI 整合流程（文字擷取→API→輸出） |

所有原始碼都包含詳盡的中文註解。完整的資料流程圖、關鍵路徑詳解與 6 項核心設計理念，請見 **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**。

### 散布

推送 `v*` 格式的 Git 標籤即可觸發 GitHub Actions 自動建置並上傳 DMG：

```bash
git tag v0.6.0
git push origin v0.6.0
```

建置流程：安裝 Homebrew 相依套件 → 封裝 CLI 工具 → `xcodebuild build` → 擷取 `.app` → 產生 `.dmg` → 上傳到 Release。工作流程定義於 [.github/workflows/release.yml](.github/workflows/release.yml)。

## 文件

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — 完整架構、資料流程與設計理念
- [web/README.md](web/README.md) — Web 版完整 API 一覽與安全強化建議
- [CHANGELOG.md](CHANGELOG.md) — 版本變更記錄

## 回饋

遇到轉換失敗、想提出新功能或回報 Bug，歡迎開 Issue：

- [Bug 回報](https://github.com/blackjaxx/PDFConverter/issues/new?template=bug-report.md)
- [功能建議](https://github.com/blackjaxx/PDFConverter/issues/new?template=feature-request.md)

## 授權條款

本專案以 [MIT License](LICENSE) 發布，供學習、研究與二次開發使用。

隨附的 Poppler、qpdf、Ghostscript、Tesseract 等第三方工具請遵守各自的開源授權。LibreOffice 不包含在 DMG 中；Office 轉換引擎會優先嘗試系統既有的 Microsoft Office 或 Apple iWork，僅在兩者都無法使用時才提示安裝 LibreOffice。
