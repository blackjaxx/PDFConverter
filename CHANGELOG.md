# 更新日志

所有对本项目有重大变更的版本都记录于此。格式基于 [Keep a Changelog](https://keepachangelog.com/)。

## [Unreleased]

### 新增
- **桌面版完整国际化**：界面支持 11 种语言（简体中文、繁體中文、English、日本語、
  한국어、Русский、Français、Español、Deutsch、Português、Italiano）。
  在「设置 → 界面语言」中可运行时切换，切换后界面文案即时刷新，无需重启。
  语言偏好会持久化，并在下次启动时按系统语言自动匹配。
- 本地化基础设施：核心包通过 `L10n` 抽象查找文案，由 App 层注入 Bundle 实现，
  使 Swift Package 库目标也能正确读取宿主的 `.lproj` 资源
- 新增 11 个 `.lproj` 语言包，每份 125 条文案，覆盖界面标签、转换类型名、
  错误描述与设置项

### 计划中
- Web 版国际化：界面语言切换与多语言文案包

## [0.5.2] - 2026-11-07

### 修复
- **侧边栏列表与窗口红绿灯按钮重叠**（macOS 26+ 用户实测）：macOS 26（Liquid Glass）
  下，详情列的「固定高度横幅 + 无限扩展 HSplitView」VStack 组合会使窗口标题栏条带
  在侧边栏列表滚动时塌陷，滚动渐隐效果失效，列表全出血绘制到红绿灯区域。
  修复：HSplitView 直接作为 detail 根，错误横幅改为窗口顶部 overlay 悬浮层。
  通过最小复现实验逐项定位（横幅/HSplitView/sheet 单独使用均正常，仅该组合触发）
- App 版本号同步 0.5.2

## [0.5.1] - 2026-11-07

### 修复
- **HTML → PDF 永久挂起**：`WKWebView.navigationDelegate` 为 weak 引用，临时创建的
  delegate 立即释放导致 `didFinish` 永不回调、continuation 永不 resume。现在渲染期间
  强持有 webView 与 delegate，并新增 30 秒超时保护与双重 resume 防护
- **旋转页面丢内容**：PDFKitEngine 之前在设置 `/Rotate` 的同时又交换 `mediaBox` 尺寸，
  相当于双重旋转，实测页面顶部内容（页眉等）被直接裁掉。现在只设置 `/Rotate`（无损）
- **Office 原生导出永远失败**：AppleScript 中 `quoted form of POSIX file` 为无效强制转换、
  Word 参数标签 `filename` 应为 `file name`、iWork 的 `export to PDF:` 语法不合法，
  导致 MS Office / iWork 路径全部静默失败、一律回退 LibreOffice。已改为各应用标准语法
- **单元测试互相矛盾**（3 个失败）：`htmlToPDF` 被测试同时要求「requiresNetwork == true」
  和「核心包必须有引擎」，与实现（本地 WebKit 渲染、引擎在 App 层注册）冲突。
  新增 `ConversionType.engineProvidedByAppLayer` 明确 App 层托管类型的语义
- **JPEG 质量参数未生效**：`parameters.jpegQuality` 此前从未传给 pdftoppm，
  现通过 `-jpegopt quality=<0-100>` 生效
- **PDF → 文本页码范围**：只填起始页（处理到最后一页）时整个范围被静默忽略
- **qpdf 拆分结果混入输入文件**：默认输出目录为输入目录时，`hasPrefix` 过滤会把
  输入 PDF 本身列进输出结果
- **OCR 语言为空时任务失败**：语言列表被清空后 `-l ""` 会导致 tesseract 报错，
  现在为空时省略 `-l` 使用默认语言
- **ToolLocator 黑名单只写不读**：捆绑工具损坏时每次查找都重复执行子进程探测，
  现在黑名单生效并在 `configure` 时重置
- **功能可用却显示「预览」徽章**：`pdfToTIFF`、`htmlToPDF` 补入 `isAvailableInMVP`

### 文档
- README 本地构建章节明确：源码运行时 `Resources/tools/` 为空，必须先
  `brew install poppler qpdf ghostscript tesseract`，否则大部分功能启动即报工具缺失
- App 版本号 MARKETING_VERSION 0.1.0 → 0.5.1（此前历次 Release 均未同步）

## [0.5.0] - 2026-08-24

### 修复
- **侧边栏与窗口红绿灯按钮重叠**：Sidebar List 缺少 `navigationTitle`，内容顶进标题栏区域

### 新增
- **设置页「存储与卸载」区域**：内置工具位置、卸载方式（拖废纸篓零残留）、钥匙串说明
- **临时文件管理**：显示 `$TMPDIR/PDFConverter/` 残留数量 + 一键清理按钮（`TempCleaner`）
- **Office 第三方依赖说明**：明确 App 不会代为下载 Office/iWork/LibreOffice

## [0.4.9] - 2026-07-22

### UI 重构
- HSplitView 可拖拽布局替代硬编码 HStack
- 「开始转换」移到顶部工具栏（Cmd+Return）
- JobQueue/Sidebar/DropZone/Options 全面视觉优化
- StatusBadge 独立组件 + JobStatus 扩展
- 修复 macOS 14+ API 在 macOS 13 target 下编译失败

### 性能
- **OfficeAvailability 10 秒缓存**：避免 SwiftUI body 重渲染时重复查 NSWorkspace
- **LogStore 智能订阅**：从 1 秒轮询改为 AsyncStream 订阅，零延迟 + 无新日志零开销
- **AppLogger version 机制**：每次 log() 递增版本号，订阅者可实时感知

### 健壮性
- **TesseractEngine 原子操作**：`replaceItemAt` 替代「先 remove 再 move」，防止中间失败丢文件
- **dependabot.yml**：自动检测 GitHub Actions 和 SwiftPM 依赖更新

### 清理
- 删除 ErrorBanner 中未使用的 `@State showDetail`

## [0.4.6] - 2026-07-15

### 修复
- **AppError 按钮 callback 修复**："安装指引" 和 "前往设置" 按钮点击不再无反应
  - 引入 `AppErrorContext`，把 `callback` 改为 `(AppErrorContext) -> Void`
  - `AppViewModel` 注册三个 handler 真正打开对应 UI
- **删除空函数**：`AppViewModel.clearError()` 已被 ErrorCenter 取代，移除死代码
- **`removeJob` 内存泄漏修复**：从队列移除任务时同步清理 `notifiedJobFailures` 集合
- **`clearCompletedJobs` 同步清理**：清空已完成任务时同步清理通知集合
- **日志防爆**：失败任务的 stderr 截断到 2KB
- **错误 API 重命名**：`missingLibreOffice` → `missingOfficeBackend`（更准确）

### 工程
- **CI 添加单元测试**：`release.yml` 在打包前先跑 `swift test`
- **CHANGELOG.md 创建**：集中记录所有变更

## [0.4.5] - 2026-07-15

### 新增
- **应用日志系统**：os.Logger + 内存缓冲（最近 500 条）
- **应用内日志查看器**：设置页面 → 调试日志 → 查看日志
- **Console.app 集成**：一键打开 macOS 统一日志系统
- **迈阿密海滩风格应用图标**：粉色渐变 + 棕榈树 + 太阳 + PDF 文档
- **README 完善**：新增「系统要求与运行环境」章节

### 修复
- LogStore Swift 6 self capture 编译错误
- project.pbxproj 漏注册新文件到 PBXBuildFile

## [0.4.4] - 2026-07-15

### 新增
- **重置/删除功能补全**：
  - 文件列表：单文件删除按钮、顶部清空全部
  - 参数面板：每类型重置 + 全部重置按钮（含确认对话框）
  - 输出文件夹：清除按钮（恢复默认）
  - 任务队列：单条删除、清空已完成、清空全部
  - 侧边栏：重置为默认类型按钮

## [0.4.3] - 2026-07-15

### 新增
- **完整错误提示系统**：
  - `AppError` 模型：severity + title + message + details + actions
  - `ErrorCenter`：全局错误状态管理（自动去重、5 秒自动消失、保留 50 条历史）
  - `ErrorBannerList`：多层级错误横幅（info/warning/error）
  - 失败任务可点击查看完整 stderr
  - Pre-flight 检查：用户点击转换前先检测后端
  - Office 安装指引 Sheet

## [0.4.2] - 2026-07-15

### 修复
- **进度条不动（致命）**：`AppViewModel.bootstrap` 没有传 progressHandler
- **UI 不自动响应任务状态**：JobOrchestrator 新增 `observeJobs() -> AsyncStream<[ConversionJob]>`
- **ProgressView 完成时消失**：running + completed 都显示
- **Poppler 输出文件名前缀**：用 input stem 而非 `page-N`
- **Tesseract tessdata 路径**：以 `/` 结尾

## [0.4.1] - 2026-07-14

### 修复
- **Office 文档功能可见性**：
  - `ConversionType.isAvailableInMVP` 补全 `pdfToWord/pdfToExcel`
  - `groupedTypes` 始终显示 Office 分类
  - `SidebarView` 显示「需安装」徽章
  - `ConversionOptionsView` 显示安装指引
- **Swift 6 编译错误**：`JobOrchestrator` 之前的 commit 漏了 `var job` 捕获修复

## [0.4.0] - 2026-07-14

### 新增
- **OfficeAutomationEngine**：链式降级转换 Office 文档
  - Microsoft Office → Apple iWork → LibreOffice
  - 通过 AppleScript 调用 Office/iWork，零安装
- **应用图标（基础版）**：10 个 PNG 16-1024px

### 修复
- `LibreOfficeEngine.supportedTypes()` 缺失闭合大括号
- `OfficeAutomationEngine` 缺失 `import AppKit`

## [0.3.x] - 早期版本

参见 [Git history](https://github.com/blackjaxx/PDFConverter/commits/main) 了解 v0.3.x 系列。

---

[Unreleased]: https://github.com/blackjaxx/PDFConverter/compare/v0.4.6...HEAD
[0.4.6]: https://github.com/blackjaxx/PDFConverter/compare/v0.4.5...v0.4.6
[0.4.5]: https://github.com/blackjaxx/PDFConverter/compare/v0.4.4...v0.4.5
[0.4.4]: https://github.com/blackjaxx/PDFConverter/compare/v0.4.3...v0.4.4
[0.4.3]: https://github.com/blackjaxx/PDFConverter/compare/v0.4.2...v0.4.3
[0.4.2]: https://github.com/blackjaxx/PDFConverter/compare/v0.4.1...v0.4.2
[0.4.1]: https://github.com/blackjaxx/PDFConverter/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/blackjaxx/PDFConverter/compare/v0.3.22...v0.4.0
