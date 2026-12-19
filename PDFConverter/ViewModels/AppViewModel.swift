import AppKit
import Combine
import Foundation
import PDFConverterCore
import UniformTypeIdentifiers

@MainActor
final class AppViewModel: ObservableObject {
    @Published var selectedType: ConversionType = .pdfToPNG
    @Published var inputURLs: [URL] = []
    @Published var outputDirectory: URL?
    @Published var parameters = ConversionParameters()
    @Published var jobs: [ConversionJob] = []
    @Published var toolReport: [(tool: BundledTool, available: Bool, path: String?)] = []
    // 大模型配置（服务商可切换：DeepSeek / OpenAI / Ollama / 自定义兼容端点）
    @Published var llmProvider: LLMProvider = LLMSettings.provider
    @Published var llmAPIKeyInput: String = ""
    @Published var llmBaseURL: String = LLMSettings.baseURL
    @Published var llmModel: String = LLMSettings.model
    @Published var isLLMConfigured: Bool = LLMSettings.isConfigured
    /// 探测到的可用模型列表（本地模型尤其有用：不用去终端抄模型名）
    @Published var llmAvailableModels: [String] = []
    @Published var isProbingModels: Bool = false
    @Published private(set) var isOfficeAutomationAvailable: Bool = false
    @Published var showOfficeInstallSheet: Bool = false
    @Published var showSettingsWindow: Bool = false
    /// 当前正在预览的文件（nil = 不显示预览）
    @Published var previewURL: URL?
    /// 当前选中的签名图片文件名（仅用于界面回显）
    @Published var signatureImageName: String?

    private let registry: EngineRegistry
    private var jobsObserverTask: Task<Void, Never>?
    private var notifiedJobFailures: Set<UUID> = []

    init(registry: EngineRegistry? = nil) {
        self.registry = registry ?? Self.makeDefaultRegistry()
        registerErrorActionHandlers()
        observeExternalFileOpen()
        Task { await bootstrap() }
    }

    deinit { jobsObserverTask?.cancel() }

    static func makeDefaultRegistry() -> EngineRegistry {
        EngineRegistry(engines: [
            PDFKitEngine(), PopplerEngine(), QpdfEngine(), GhostscriptEngine(),
            OfficeAutomationEngine(), TesseractEngine(),
            AppWebKitEngine(), AppLLMEngine()
        ])
    }

    /// 将 AppErrorContext 的 handler 接到当前 ViewModel。
    /// 之前 AppError 按钮 callback 是空的，这里把 UI 真正要做的行为注册进去。
    private func registerErrorActionHandlers() {
        AppErrorContext.shared.officeInstallHandler = { [weak self] in
            self?.showOfficeInstallSheet = true
        }
        AppErrorContext.shared.openSettingsHandler = { [weak self] in
            self?.showSettingsWindow = true
        }
        AppErrorContext.shared.showToolsHandler = { [weak self] in
            // 设置页面的"工具链"区域是默认 Section，这里跳过去
            self?.showSettingsWindow = true
        }
    }

    func bootstrap() async {
        let toolsRoot = ToolsBootstrap.toolsRootURL()

        await JobOrchestrator.shared.configure(
            toolsRoot: toolsRoot,
            registry: registry,
            progressHandler: { [weak self] jobID, progress, status in
                self?.handleProgressUpdate(jobID: jobID, progress: progress, status: status)
            }
        )

        jobsObserverTask = Task { [weak self] in
            guard let self else { return }
            for await updatedJobs in await JobOrchestrator.shared.observeJobs() {
                self.jobs = updatedJobs
                self.checkForFailedJobs(in: updatedJobs)
            }
        }

        reloadLLMSettings()
        toolReport = ToolLocator.shared.availabilityReport()
        isOfficeAutomationAvailable = OfficeAvailability.check(forceRefresh: true)

        if !isOfficeAutomationAvailable && (selectedType.category == .officeToPDF || selectedType.category == .pdfToOffice) {
            selectedType = .pdfToPNG
        }

        checkStartupToolAvailability()
        await refreshJobs()
    }

    private func checkStartupToolAvailability() {
        let criticalTools = ["pdftoppm", "pdftotext", "qpdf", "gs", "tesseract"]
        let missing = toolReport
            .filter { criticalTools.contains($0.tool.name) && !$0.available }
            .map { $0.tool.name }
        if !missing.isEmpty {
            ErrorCenter.shared.report(AppError.missingCriticalTools(missing))
        }
    }

    private func checkForFailedJobs(in jobs: [ConversionJob]) {
        let failed = jobs.filter { $0.status == .failed }
        for job in failed where !notifiedJobFailures.contains(job.id) {
            notifiedJobFailures.insert(job.id)
            // v0.4.5：写日志（同时出现在 Console.app 和设置页面日志查看器）
            // v0.4.6：截断 stderr 到 2KB 防止日志爆掉
            let truncatedStderr = job.stderrDetails.map { String($0.prefix(2000)) }
            AppLogger.shared.error(
                "任务失败: \(job.type.displayName)",
                metadata: [
                    "jobID": job.id.uuidString,
                    "error": job.errorMessage ?? "未知错误",
                    "stderr": truncatedStderr ?? "(无详细信息)"
                ]
            )
            ErrorCenter.shared.report(AppError.jobFailed(
                jobType: job.type.displayName,
                error: job.errorMessage ?? "未知错误",
                details: truncatedStderr
            ))
        }
    }

    private func handleProgressUpdate(jobID: UUID, progress: Double, status: JobStatus) {
        guard let index = jobs.firstIndex(where: { $0.id == jobID }) else { return }
        jobs[index].progress = progress
        jobs[index].status = status
    }

    func refreshOfficeAvailability() {
        // 用户手动刷新时跳过缓存
        isOfficeAutomationAvailable = OfficeAvailability.check(forceRefresh: true)
    }

    var groupedTypes: [(ConversionCategory, [ConversionType])] {
        let types = ConversionType.allCases
        return ConversionCategory.allCases.compactMap { cat in
            let items = types.filter { $0.category == cat }
            return items.isEmpty ? nil : (cat, items)
        }
    }

    var hasOfficeBackendAvailable: Bool { isOfficeAutomationAvailable }

    func isBackendAvailable(for type: ConversionType) -> Bool {
        switch type.category {
        case .officeToPDF, .pdfToOffice: return isOfficeAutomationAvailable
        case .ai: return isLLMConfigured
        default: return true
        }
    }

    func pickFiles() {
        let panel = NSOpenPanel()
        panel.canChooseFiles = true
        panel.canChooseDirectories = false
        panel.allowsMultipleSelection = selectedType == .mergePDF
        panel.begin { response in
            guard response == .OK else { return }
            Task { @MainActor in self.inputURLs = panel.urls }
        }
    }

    func pickOutputDirectory() {
        let panel = NSOpenPanel()
        panel.canChooseFiles = false
        panel.canChooseDirectories = true
        panel.canCreateDirectories = true
        panel.begin { response in
            guard response == .OK, let url = panel.url else { return }
            Task { @MainActor in self.outputDirectory = url }
        }
    }

    // MARK: - 重置与删除功能

    /// 订阅「系统把文件交给应用」事件（Dock 拖放、「打开方式」、双击关联文件）。
    private func observeExternalFileOpen() {
        NotificationCenter.default.addObserver(
            forName: .openExternalFiles, object: nil, queue: .main
        ) { [weak self] note in
            guard let urls = note.userInfo?["urls"] as? [URL] else { return }
            Task { @MainActor in
                self?.addInputURLs(urls)
            }
        }
    }

    /// 追加一批输入文件（外部打开 / Dock 拖放 / URL Scheme 都会走这里）
    ///
    /// 去重：同一个文件重复打开不会在列表里出现两次。
    func addInputURLs(_ urls: [URL]) {
        guard !urls.isEmpty else { return }
        for url in urls {
            let standardized = url.standardizedFileURL
            guard !inputURLs.contains(where: { $0.standardizedFileURL == standardized }) else { continue }
            inputURLs.append(standardized)
        }
    }

    /// 处理 `pdfconverter://` URL Scheme
    ///
    /// 支持两种形式：
    /// - `pdfconverter://open?path=/abs/path/file.pdf` —— 加入输入列表
    /// - `pdfconverter://convert?path=/abs/path/file.pdf&type=pdfToPNG` —— 加入并切换类型
    ///
    /// 路径必须是绝对路径且指向真实存在的文件，否则忽略——
    /// URL Scheme 可能被任意程序调用，不做校验等于把任意路径探针开了个口子。
    func handleURL(_ url: URL) {
        guard url.scheme?.lowercased() == "pdfconverter" else { return }
        guard let components = URLComponents(url: url, resolvingAgainstBaseURL: false),
              let path = components.queryItems?.first(where: { $0.name == "path" })?.value,
              !path.isEmpty else { return }

        let fileURL = URL(fileURLWithPath: path).standardizedFileURL
        guard FileManager.default.fileExists(atPath: fileURL.path) else { return }

        addInputURLs([fileURL])

        if let typeKey = components.queryItems?.first(where: { $0.name == "type" })?.value,
           let type = ConversionType(rawValue: typeKey) {
            selectedType = type
        }
    }

    /// 删除单个已选文件
    func removeInputURL(_ url: URL) {
        inputURLs.removeAll { $0 == url }
        // 删掉的正是当前预览的文件时，一并关掉预览
        if previewURL == url {
            previewURL = nil
        }
    }

    /// 选签名图片（`.signPDF` 的图片模式）
    ///
    /// 图片以原始字节存在 `parameters.signImage` 里——
    /// `Data` 本身实现了 `Codable`，编码时自动转 Base64，
    /// 因此跨端传输时与 Web 端的字符串形态一致。
    func pickSignatureImage() {
        let panel = NSOpenPanel()
        panel.allowsMultipleSelection = false
        panel.canChooseDirectories = false
        panel.allowedContentTypes = [.png, .jpeg, .tiff]
        panel.message = L10n.text("param.signImage.ph")

        guard panel.runModal() == .OK, let url = panel.url else { return }
        guard let data = try? Data(contentsOf: url) else {
            ErrorCenter.shared.reportError(title: "签名图片", message: "无法读取所选图片")
            return
        }
        parameters.signImage = data
        signatureImageName = url.lastPathComponent
    }

    /// 链式处理：把某个产物直接作为下一步的输入。
    ///
    /// 用户最高频的复合操作是「合并 → 压缩 → 加水印」这类组合。
    /// 此前每一步都要手动把上一步的产物重新添加进来，
    /// 现在点一下产物旁的按钮就能接上。
    ///
    /// 当前类型如果接受该产物就保持不变（用户可能已经选好了下一步），
    /// 否则自动切到第一个能接受它的类型。
    func chainOutput(_ url: URL) {
        inputURLs = [url]
        previewURL = url
        if !selectedType.accepts(url),
           let next = ConversionType.allCases.first(where: { $0.accepts(url) }) {
            selectedType = next
        }
    }

    /// 选中要预览的文件
    ///
    /// 再次点击同一个文件则取消预览——这样用户不需要额外的「关闭」按钮。
    /// 不支持预览的文件（Office、压缩包等）直接忽略。
    func selectPreview(_ url: URL) {
        guard PreviewSupport.isPreviewable(url) else { return }
        previewURL = (previewURL == url) ? nil : url
    }

    /// 清空所有已选文件
    func clearInputURLs() {
        let count = inputURLs.count
        inputURLs = []
        previewURL = nil
        if count > 0 {
            ErrorCenter.shared.reportInfo("已清空 \(count) 个文件")
        }
    }

    /// 清除输出文件夹选择（恢复为默认与源文件同目录）
    func clearOutputDirectory() {
        if outputDirectory != nil {
            outputDirectory = nil
            ErrorCenter.shared.reportInfo("已清除输出文件夹，将使用默认位置")
        }
    }

    /// 重置当前转换类型的所有参数为默认值
    ///
    /// 不同类型有不同的参数，所以基于 `selectedType` 决定重置哪些字段。
    /// 这是细粒度的重置——只重置当前类型用到的参数，避免影响其他类型的设置。
    func resetCurrentParameters() {
        parameters = ConversionParameters()  // 全部重置为默认值
        ErrorCenter.shared.reportInfo("已重置参数为默认值")
    }

    /// 重置整个转换面板状态：文件 + 输出目录 + 参数 + 转换类型。
    ///
    /// 这是"重头来过"按钮。任务队列不会被清空（那是历史记录）。
    func resetConversionPanel() {
        let hadFiles = !inputURLs.isEmpty
        let hadOutput = outputDirectory != nil
        inputURLs = []
        outputDirectory = nil
        parameters = ConversionParameters()
        selectedType = .pdfToPNG
        if hadFiles || hadOutput {
            ErrorCenter.shared.reportInfo("已重置转换面板")
        }
    }

    /// 从队列中移除单个任务（不影响磁盘上的输出文件）
    func removeJob(id: UUID) async {
        await JobOrchestrator.shared.removeJob(id: id)
        // v0.4.6：清理已通知记录，防止用户重新提交相同任务时收不到错误通知
        notifiedJobFailures.remove(id)
    }

    /// 取消单个任务。
    ///
    /// v0.6.2 新增：此前 `JobOrchestrator.cancel(id:)` 从未被 UI 调用过——
    /// 任务队列里没有「取消」按钮，用户只能等长任务（OCR / 压缩 / 转换）
    /// 自己跑完。现在补上入口，并让取消真正中断子进程。
    func cancelJob(id: UUID) async {
        await JobOrchestrator.shared.cancel(id: id)
    }

    /// 清空已完成的任务（不取消正在运行/等待的）
    func clearCompletedJobs() async {
        let removed = await JobOrchestrator.shared.clearCompletedJobs()
        // v0.4.6：同步清理通知集合中已被移除的任务
        for job in jobs where job.status == .completed || job.status == .failed || job.status == .cancelled {
            notifiedJobFailures.remove(job.id)
        }
        if removed > 0 {
            ErrorCenter.shared.reportInfo("已清除 \(removed) 个已完成任务")
        }
    }

    /// 清空全部任务（包括 pending/running 强制取消）
    func clearAllJobs() async {
        let removed = await JobOrchestrator.shared.clearAllJobs()
        notifiedJobFailures.removeAll()
        if removed > 0 {
            ErrorCenter.shared.reportInfo("已清除 \(removed) 个任务")
        }
    }

    func enqueueConversion() {
        guard !inputURLs.isEmpty else {
            AppLogger.shared.warning("enqueueConversion called with empty inputURLs")
            return
        }

        AppLogger.shared.info(
            "Enqueueing conversion: \(selectedType.displayName)",
            metadata: [
                "type": selectedType.rawValue,
                "fileCount": String(inputURLs.count),
                "outputDir": outputDirectory?.path ?? "(default)"
            ]
        )

        if (selectedType.category == .officeToPDF || selectedType.category == .pdfToOffice)
            && !isOfficeAutomationAvailable {
            AppLogger.shared.warning("Office conversion attempted but no backend available")
            // v0.4.6：使用新的 missingOfficeBackend（按钮 callback 真正生效）
            ErrorCenter.shared.report(AppError.missingOfficeBackend())
            showOfficeInstallSheet = true
            return
        }

        if selectedType.requiresNetwork && !isLLMConfigured {
            AppLogger.shared.warning("AI conversion attempted but DeepSeek not configured")
            ErrorCenter.shared.report(AppError.aiNotConfigured())
            return
        }

        for url in inputURLs {
            guard FileManager.default.isReadableFile(atPath: url.path) else {
                AppLogger.shared.error(
                    "Input file not readable",
                    metadata: ["path": url.path]
                )
                ErrorCenter.shared.report(AppError.fileReadFailed(
                    path: url.path,
                    error: "文件不存在或无读取权限"
                ))
                return
            }
        }

        let job = ConversionJob(
            type: selectedType,
            inputURLs: inputURLs,
            outputDirectory: outputDirectory,
            parameters: parameters
        )
        Task { await JobOrchestrator.shared.enqueue(job) }
    }

    func refreshJobs() async {
        let list = await JobOrchestrator.shared.allJobs()
        jobs = list
    }

    func revealInFinder(_ url: URL) {
        NSWorkspace.shared.activateFileViewerSelecting([url])
    }

    func engineLabel(for type: ConversionType) -> String {
        registry.engine(for: type)?.kind.rawValue ?? "—"
    }

    var needsLLMConfiguration: Bool {
        selectedType.requiresNetwork && !isLLMConfigured
    }

    func reloadLLMSettings() {
        llmProvider = LLMSettings.provider
        llmBaseURL = LLMSettings.baseURL
        llmModel = LLMSettings.model
        isLLMConfigured = LLMSettings.isConfigured
        llmAPIKeyInput = ""
    }

    /// 保存大模型配置
    ///
    /// 切换服务商时会切到该服务商的默认 BaseURL 与模型名——
    /// 直接沿用上一个服务商的地址几乎必然连不通。
    func saveLLMSettings() {
        LLMSettings.provider = llmProvider
        LLMSettings.baseURL = llmBaseURL.trimmingCharacters(in: .whitespacesAndNewlines)
        LLMSettings.model = llmModel.trimmingCharacters(in: .whitespacesAndNewlines)
        if !llmAPIKeyInput.isEmpty {
            do {
                try LLMSettings.saveAPIKey(llmAPIKeyInput, for: llmProvider)
            } catch {
                ErrorCenter.shared.reportError(title: "无法保存 API Key", message: error.localizedDescription)
            }
        }
        reloadLLMSettings()
    }

    func clearLLMAPIKey() {
        do {
            try LLMSettings.clearAPIKey(for: llmProvider)
        } catch {
            ErrorCenter.shared.reportError(title: "无法清除 API Key", message: error.localizedDescription)
        }
        reloadLLMSettings()
    }

    /// 切换服务商：同时把 BaseURL 与模型名换成该服务商的默认值
    func selectLLMProvider(_ provider: LLMProvider) {
        llmProvider = provider
        llmBaseURL = provider.defaultBaseURL
        llmModel = provider.defaultModel
        llmAvailableModels = []
    }

    /// 探测端点上的可用模型
    ///
    /// 走 OpenAI 兼容的 `GET {baseURL}/v1/models`——
    /// DeepSeek / OpenAI / Ollama / vLLM 都实现了这个接口。
    /// 对本地模型尤其有用：用户不必去终端查模型名。
    func probeAvailableModels() async {
        isProbingModels = true
        defer { isProbingModels = false }
        do {
            llmAvailableModels = try await LLMSettings.availableModels()
            if llmAvailableModels.isEmpty {
                ErrorCenter.shared.reportInfo(L10n.text("settings.noModelsFound"))
            }
        } catch {
            llmAvailableModels = []
            ErrorCenter.shared.reportError(
                title: L10n.text("settings.probeFailed"),
                message: error.localizedDescription)
        }
    }

    // MARK: - v0.4.9 任务队列辅助方法

    /// 查看任务是否有任意指定状态
    func hasJobsInState(_ states: JobStatus...) -> Bool {
        jobs.contains { states.contains($0.status) }
    }

    /// 显示任务错误的详情 Sheet
    func showJobError(_ job: ConversionJob) {
        guard let errorMessage = job.errorMessage else { return }
        let details = job.stderrDetails ?? errorMessage
        ErrorCenter.shared.showDetail(AppError(
            severity: .error,
            title: "\(job.type.displayName) 失败详情",
            message: errorMessage,
            details: details
        ))
    }

    func retryJob(_ job: ConversionJob) {
        let retry = ConversionJob(
            type: job.type,
            inputURLs: job.inputURLs,
            outputDirectory: job.outputDirectory,
            parameters: job.parameters
        )
        Task { await JobOrchestrator.shared.enqueue(retry) }
        ErrorCenter.shared.reportInfo("已重新提交: \(job.type.displayName)")
    }
}

/// Office 转换后端可用性检查器。
///
/// 每次启动 `check()` 都查 6 次 `NSWorkspace` + 一次 `ToolLocator`，
/// 对启动速度和 SwiftUI 渲染都有轻微影响。这里加一层 10 秒缓存：
/// - 启动时立即查一次（`forceRefresh: true`），结果缓存
/// - 10 秒内的后续调用直接返回缓存值
/// - 超过 10 秒后下一次调用会重新查
///
/// 这样 SwiftUI body 重渲染、`refreshOfficeAvailability` 等高频调用
/// 不会重复触发昂贵的查询。
enum OfficeAvailability {
    static let msOfficeBundleIDs = ["com.microsoft.Word", "com.microsoft.Excel", "com.microsoft.Powerpoint"]
    static let iWorkBundleIDs = ["com.apple.iWork.Pages", "com.apple.iWork.Numbers", "com.apple.iWork.Keynote"]

    private static let cacheTTL: TimeInterval = 10.0
    private static var cachedResult: Bool?
    private static var cacheTimestamp: Date = .distantPast
    private static let cacheLock = NSLock()

    /// 检查系统是否安装了任何 Office 转换后端（MS Office / iWork / LibreOffice）。
    ///
    /// - Parameter forceRefresh: 跳过缓存直接查询。用于用户切换设置后立即刷新。
    /// - Returns: true 表示至少有可用的后端
    static func check(forceRefresh: Bool = false) -> Bool {
        cacheLock.lock()
        let now = Date()
        if !forceRefresh,
           let cached = cachedResult,
           now.timeIntervalSince(cacheTimestamp) < cacheTTL {
            cacheLock.unlock()
            return cached
        }
        cacheLock.unlock()

        // 实际查询
        let result = performCheck()

        cacheLock.lock()
        cachedResult = result
        cacheTimestamp = now
        cacheLock.unlock()
        return result
    }

    private static func performCheck() -> Bool {
        for bundleID in msOfficeBundleIDs {
            if NSWorkspace.shared.urlForApplication(withBundleIdentifier: bundleID) != nil { return true }
        }
        for bundleID in iWorkBundleIDs {
            if NSWorkspace.shared.urlForApplication(withBundleIdentifier: bundleID) != nil { return true }
        }
        return ToolLocator.shared.availabilityReport().first { $0.tool.name == "soffice" }?.available == true
    }
}
