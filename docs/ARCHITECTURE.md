# 架构文档

本文档是 PDFConverter 的完整技术架构说明：分层结构、数据流、关键路径与核心设计思想。
面向想读源码或做二次开发的同学。只想用的话，看 [README](../README.md) 即可。

- [分层结构](#分层结构)
- [引擎地图](#引擎地图)
- [可扩展性](#可扩展性)
- [AI 流水线](#ai-流水线)
- [完整数据流](#完整数据流从开始转换到文件生成)
- [关键路径详解](#关键路径详解)
- [核心设计思想](#核心设计思想)
- [非 App Store 分发](#非--app-store-分发)
- [任务流程](#任务流程)

---

## 分层结构

```
┌─────────────────────────────────────────┐
│  PDFConverter (SwiftUI App)             │
│  - Views / AppViewModel                 │
│  - AppWebKitEngine (WKWebView → PDF)    │
└─────────────────┬───────────────────────┘
                  │ import PDFConverterCore
┌─────────────────▼───────────────────────┐
│  PDFConverterCore (Swift Package)       │
│  ConversionType / ConversionJob         │
│  ConversionEngine protocol              │
│  EngineRegistry → JobOrchestrator       │
│  ToolLocator + ProcessRunner            │
└─────────────────┬───────────────────────┘
                  │ Process / PDFKit
┌─────────────────▼───────────────────────┐
│  Bundled CLI + system PDFKit            │
└─────────────────────────────────────────┘
```

## 引擎地图

| 引擎 | 支持的类型 |
|------|-----------|
| PDFKit | 图片→PDF, 合并, 旋转, 水印 |
| Poppler | PDF→PNG/JPEG/TIFF, PDF→文本 |
| qpdf | 拆分, 加密, 解密 |
| Ghostscript | 压缩 |
| LibreOffice | Office↔PDF/Word/Excel |
| Tesseract | OCR 可搜索 PDF |
| WebKit (App) | HTML→PDF |
| DeepSeek (App) | AI 摘要 / 翻译 / Markdown |

## 可扩展性

新增一种转换类型只需要四步：

| 步骤 | 操作 |
|------|------|
| 1 | 在 `ConversionType` + `ConversionCategory` 增加枚举 |
| 2 | 在引擎上实现 `supportedTypes()` 与 `convert()` |
| 3 | 在 `EngineRegistry` 的初始化列表中注册（或通过 `EngineRegistry(engines:)` 注入） |
| 4 | 如有需要，在 `ConversionOptionsView` 中补充 UI 参数 |

App 层专属引擎（如 WebKit）位于 app target，但同样遵循 Core 中的 `ConversionEngine` 协议。

### AI 流水线

1. `PDFTextExtractor`（Poppler `pdftotext`）
2. `DeepSeekClient` → `POST /v1/chat/completions`
3. 写出 `.md` 输出文件

API Key 存储在 Keychain；base URL / 模型名存储在 UserDefaults。

## 非 App Store 分发

- `com.apple.security.app-sandbox` = **false**
- 二进制工具打包在 `Resources/tools` 下
- 开发环境下可回退到系统 `PATH`

## 任务流程

1. UI 构建 `ConversionJob`
2. `JobOrchestrator.enqueue` → 队列
3. 通过 `EngineRegistry` 解析引擎
4. `ConversionContext` 携带临时工作目录
5. 引擎执行 CLI 或 PDFKit 调用
6. 输出文件移动到用户目录
7. 状态通过 handler 推送回 UI

---

## 完整架构图

## 项目架构

```
┌──────────────────────────────────────────────────┐
│   PDFConverter（SwiftUI App 层）                   │
│   ├── App/PDFConverterApp.swift    → 应用入口       │
│   ├── Views/                      → UI 视图        │
│   ├── ViewModels/AppViewModel.swift → 核心 ViewModel │
│   ├── Services/AppWebKitEngine.swift → HTML→PDF    │
│   └── Services/AI/                → DeepSeek 集成   │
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

## 数据流：从「开始转换」到文件生成

下图展示一次完整的转换流程，涉及 SwiftUI 视图层、ViewModel 层、Core 层引擎层和外部 CLI 工具：

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          用户操作（SwiftUI 视图层）                            │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌──────────┐  拖拽文件   ┌──────────────┐  选类型    ┌──────────────────┐  │
│  │DropZone  │──────────▶│ FileListView │──────────▶│ ConversionPanel  │  │
│  │  View    │           │              │           │      View        │  │
│  └──────────┘           └──────────────┘           └────────┬─────────┘  │
│                                                            │ 点开始        │
│                                                            ▼              │
│  ┌──────────────┐                                  ┌──────────────────┐   │
│  │  Sidebar     │                                  │  Conversion      │   │
│  │  View        │                                  │  Options View    │   │
│  └──────────────┘                                  │ (参数:DPI/密码等) │   │
│                                                    └────────┬─────────┘   │
│                                                             │             │
│  ┌──────────────────────────────────────────────────────────▼──────────┐  │
│  │                       ContentView (主视图)                            │  │
│  └────────────────────────────────────┬─────────────────────────────────┘  │
└─────────────────────────────────────┼────────────────────────────────────┘
                                      │ @EnvironmentObject
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                       AppViewModel (@MainActor)                            │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   ┌──────────────────────────────────────────────────────────────────┐     │
│   │ @Published inputURLs / selectedType / parameters / jobs           │     │
│   └──────────────────────────────────────────────────────────────────┘     │
│              │                                            ▲                  │
│   enqueueConversion()                              AsyncStream observeJobs()│
│              │                                            │                  │
│              ▼                                            │                  │
│   ┌──────────────────────────────────────────┐            │                  │
│   │  ConversionJob(                           │            │                  │
│   │    type, inputURLs, outputDirectory,      │            │                  │
│   │    parameters                            │            │                  │
│   │  )                                       │            │                  │
│   └────────────────────┬─────────────────────┘            │                  │
│                        │                                  │                  │
│                        │ progressHandler 闭包            │                  │
│                        │ (在 MainActor 上调用)            │                  │
└────────────────────────┼──────────────────────────────────┼──────────────────┘
                         │                                  │
                         ▼                                  │
┌─────────────────────────────────────────────────────────────────────────────┐
│                  JobOrchestrator (actor, Core 层)                          │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   enqueue(job)                                                              │
│      │                                                                      │
│      ▼                                                                      │
│   queue.append(job)  ──── broadcastUpdate() ──────────────────────────────┐  │
│      │                                                                  │  │
│      ▼                                                                  │  │
│   pump()                                                               │  │
│      │  取第一个 pending 任务                                           │  │
│      │  设置 status = .running, progress = 0.05                        │  │
│      │  notify(job)  ────────▶ 触发 UI 更新 ◀───────── AsyncStream ────┘  │
│      ▼                                                                  ▲  │
│   execute(job)                                                         │  │
│      │                                                                  │  │
│      ▼                                                                  │  │
│   ┌──────────────────────────────────────────────────────────────┐    │  │
│   │  EngineRegistry.engine(for: job.type)                        │    │  │
│   │      │                                                       │    │  │
│   │      ▼                                                       │    │  │
│   │  typeIndex: [ConversionType: any ConversionEngine]           │    │  │
│   │  ┌──────────────────────────────────────────────────────┐   │    │  │
│   │  │ .pdfToPNG     → PopplerEngine                        │   │    │  │
│   │  │ .mergePDF     → PDFKitEngine                         │   │    │  │
│   │  │ .wordToPDF    → OfficeAutomationEngine ─┐            │   │    │  │
│   │  │ .ocrPDF       → TesseractEngine          │            │   │    │  │
│   │  │ .pdfAITranslate → AppLLMEngine          │            │   │    │  │
│   │  │ ...                                       │            │   │    │  │
│   │  └──────────────────────────────────────────│────────────┘   │    │  │
│   └─────────────────────────────────────────────│────────────────┘    │  │
│                                                 │                     │  │
│   ┌─────────────────────────────────────────────▼────────────────┐   │  │
│   │  engine.convert(context: ConversionContext)                  │   │  │
│   │  ┌──────────────────────────────────────────────────────────┐│   │  │
│   │  │ context.workDirectory = /tmp/PDFConverter/<job-uuid>/    ││   │  │
│   │  │ context.toolsRoot       = Resources/tools/               ││   │  │
│   │  │ context.job              = ConversionJob                  ││   │  │
│   │  └──────────────────────────────────────────────────────────┘│   │  │
│   └────────────────────────────────┬─────────────────────────────┘   │  │
│                                    │ ConversionResult                 │  │
│                                    │ { outputURLs, logs }              │  │
│                                    ▼                                  │  │
│   设置 status = .completed, progress = 1.0                            │  │
│   notify(job) ─────────▶ 触发 UI 更新 ◀───────── AsyncStream ─────────┘  │
│                                                                            │
│   （整个过程中引擎可调用 updateProgress(id:, progress:) 推送中间进度）   │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                  引擎层（Core/Engines/）                                      │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   ┌────────────────────────────────────┐                                   │
│   │  PDFKitEngine  (macOS 原生框架)     │  pngToPDF / mergePDF / rotatePDF  │
│   │  PDFDocument, PDFPage               │  → 不调用外部 CLI                  │
│   └────────────────────────────────────┘                                   │
│                                                                             │
│   ┌────────────────────────────────────┐                                   │
│   │  PopplerEngine                     │  pdfToPNG / pdfToText            │
│   │  ProcessRunner.runChecked()        │  → pdftoppm / pdftotext         │
│   │      │                             │                                   │
│   │      ▼                             │                                   │
│   │  Process(args: pdftoppm ...)       │                                   │
│   └────────────────────────────────────┘                                   │
│                                                                             │
│   ┌────────────────────────────────────┐                                   │
│   │  OfficeAutomationEngine (智能降级)  │  wordToPDF / pdfToWord            │
│   │  ┌────────────────────────────────┐│                                   │
│   │  │ 1. Microsoft Office (osascript)││                                   │
│   │  │     ↓ 失败                     ││                                   │
│   │  │ 2. Apple iWork (osascript)     ││                                   │
│   │  │     ↓ 失败                     ││                                   │
│   │  │ 3. LibreOffice (soffice --hd)  ││                                   │
│   │  └────────────────────────────────┘│                                   │
│   └────────────────────────────────────┘                                   │
│                                                                             │
│   ┌────────────────────────────────────┐                                   │
│   │  TesseractEngine / Ghostscript /   │  ocrPDF / compressPDF / ...       │
│   │  QpdfEngine / AppWebKitEngine      │  → 对应 CLI 工具                  │
│   └────────────────────────────────────┘                                   │
│                                                                             │
│   ┌────────────────────────────────────┐                                   │
│   │  AppLLMEngine (云端)               │  pdfAISummary / pdfAITranslate   │
│   │  pdftotext → DeepSeek API          │  → HTTPS POST api.deepseek.com   │
│   └────────────────────────────────────┘                                   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                  外部依赖层                                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌────────────────────────┐  ┌────────────────────┐  ┌────────────────┐    │
│  │ macOS PDFKit Framework │  │ Resources/tools/   │  │  系统 PATH      │    │
│  │ (Swift 框架,系统自带)  │  │  ├─ poppler/       │  │  ├─ soffice    │    │
│  └────────────────────────┘  │  ├─ qpdf/          │  │  └─ ...        │    │
│                             │  ├─ ghostscript/   │  └────────────────┘    │
│                             │  ├─ tesseract/     │                          │
│                             │  └─ libreoffice/   │                          │
│                             └────────────────────┘                          │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────┐           │
│  │  Keychain (存储 DeepSeek API Key)                            │           │
│  │  UserDefaults (存储 BaseURL / Model 名称)                    │           │
│  └─────────────────────────────────────────────────────────────┘           │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────┐           │
│  │  DeepSeek API  (https://api.deepseek.com)  仅 AI 功能使用     │           │
│  └─────────────────────────────────────────────────────────────┘           │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 关键路径详解

#### 1. 任务创建到入队
```
用户拖拽文件 → DropZoneView 更新 inputURLs
            → 用户选择类型 → SidebarView 更新 selectedType
            → 用户调整参数 → ConversionOptionsView 更新 parameters
            → 用户点「开始转换」→ ContentView 触发 enqueueConversion()
            → AppViewModel 创建 ConversionJob 提交到 JobOrchestrator
```

#### 2. 任务调度与执行
```
JobOrchestrator.pump() 找到第一个 pending 任务
                      设置为 running（progress = 0.05）
                      触发 notify → AppViewModel 更新 jobs[i].progress → UI 立即渲染
                      异步执行 executeJob(job)
                          → EngineRegistry 查找引擎
                          → engine.convert(context) 执行转换
                              → 引擎可调用 JobOrchestrator.updateProgress() 推送中间进度
                          → 收到 ConversionResult，设置 completed / failed
                      notify → UI 更新状态徽章和输出文件链接
                      AsyncStream 推送最新任务列表给所有订阅者
                      重新 pump() 处理下一个任务
```

#### 3. UI 响应（关键解耦）
```
JobOrchestrator 状态变化
   ├─ notify(progressHandler)        ──▶ 闭包更新 jobs 数组（in-place 修改）
   └─ broadcastUpdate(AsyncStream)   ──▶ 推送新快照给所有订阅者

AppViewModel 监听这两条路径：
   - progressHandler 闭包: 即时更新当前正在变化的任务
   - AsyncStream: 兜底推送整张任务表（兜底同步）
两路合并后 SwiftUI 自动重渲染
```

#### 4. 智能降级（OfficeAutomationEngine 专属）
```
用户转换 Word → PDF
   ├─ 检查 com.microsoft.Word 是否安装
   │     └─ 是 → AppleScript 调用 Word 导出 PDF → 完成
   │     └─ 否 ↓
   ├─ 检查 com.apple.iWork.Pages 是否安装
   │     └─ 是 → AppleScript 调用 Pages 导出 PDF → 完成
   │     └─ 否 ↓
   └─ 回退到 LibreOfficeEngine (soffice --headless --convert-to pdf)
         └─ 用户需先安装 LibreOffice（提示信息由 ConversionError.missingTool 提供）
```

## 核心设计思想

### 1. 可插拔引擎（ConversionEngine 协议）

项目的核心抽象是 `ConversionEngine` 协议。每种转换功能都由一个独立的引擎实现，只需实现三个要素：

```swift
protocol ConversionEngine {
    var kind: EngineKind { get }                          // 引擎标识
    func supportedTypes() -> Set<ConversionType>          // 支持的转换类型
    func convert(context: ConversionContext) async throws // 执行转换
}
```

**优势**：新增一种转换功能时，只需编写一个新的 Engine 并注册到 `EngineRegistry`，无需修改现有代码。

### 2. 依赖注入（EngineRegistry）

`EngineRegistry` 持有所有引擎实例，维护 `ConversionType → Engine` 的映射。支持通过构造函数注入自定义引擎列表：

- Core 包默认注册**纯本地引擎**（PDFKit、Poppler、qpdf 等）
- App 层通过 `ViewModel.makeDefaultRegistry()` 补充 **App 层引擎**（WebKit、DeepSeek）

### 3. Actor 任务编排（JobOrchestrator）

`JobOrchestrator` 是一个 Swift `actor`，保证任务队列的线程安全：

1. UI 通过 `enqueue()` 提交 `ConversionJob`
2. Actor 内部调用 `pump()` 递归调度，最多 2 个并发任务
3. 为每个任务创建独立的临时工作目录，执行完成后自动清理
4. 通过 `progressHandler` 回调通知 UI 状态更新

### 4. 三级工具查找（ToolLocator）

`ToolLocator` 按优先级查找 CLI 工具：**缓存 → App Bundle 内置 → 系统 PATH**。用 `OSAllocatedUnfairLock` 保证线程安全，首次查找后缓存结果。

### 5. 异步进程安全（ProcessRunner）

`ProcessRunner` 使用 `readabilityHandler` 实时读取子进程的 stdout/stderr 管道数据，防止大型输出（>64KB）时管道缓冲区溢出导致进程死锁。

### 6. 链式降级引擎（OfficeAutomationEngine）

`OfficeAutomationEngine` 利用 macOS 原生 AppleScript 能力，实现无需捆绑大体积工具的 Office 文档转换：

```
Microsoft Office (AppleScript) → Apple iWork (AppleScript) → LibreOffice (headless)
```

每个后端都独立检测可用性，上游失败时自动降级。这种模式避免了将 ~1.2GB 的 LibreOffice 打包进应用 DMG，同时让装了 Office 或 iWork 的用户获得零额外安装的体验。


## AI 功能（DeepSeek）

AI 功能使用 DeepSeek Chat API（兼容 OpenAI 格式），处理流程：

```
PDF 文件 → pdftotext 提取正文 → 字符截断 → DeepSeek API → 输出 .md 文件
```

**注意**：不上传原始 PDF，仅发送提取的纯文本（可在参数中限制字符数）。API Key 存储在系统钥匙串（Keychain）中。

## 增加新转换类型

在 `ConversionType` 增加 case → 实现新的 `ConversionEngine` → 在 `EngineRegistry` 注册即可。

## 分发

### 自动构建（GitHub Actions）

推送 `v*` 格式的 Git 标签即可触发自动构建：

```bash
git tag v0.6.0
git push origin v0.6.0
```

构建流程：安装 Homebrew 依赖 → 打包 CLI 工具 → `xcodebuild build` → 提取 `.app` → 生成 `.dmg` → 上传到 Release。

工作流定义在 [.github/workflows/release.yml](../.github/workflows/release.yml)。

### 本地打包

```bash
./Scripts/package-dmg.sh
```

如需分发经过公证的版本，请自行配置 Apple Developer 签名证书与 Notary Tool。
