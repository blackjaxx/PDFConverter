import SwiftUI
import PDFConverterCore
import AppKit

/// 偏好设置窗口。
///
/// v0.5.0 新增「存储与卸载」区域：明确告诉用户
/// - 工具装在哪里（App 包内，不写系统目录）
/// - 卸载是否有残留（无，拖废纸篓即彻底删除）
/// - 临时文件在哪、如何一键清理
/// - DeepSeek Key 存于钥匙串、如何清除
struct SettingsView: View {
    @EnvironmentObject private var viewModel: AppViewModel
    /// 语言管理器，用于设置界面的语言下拉框。
    @EnvironmentObject private var languageManager: LanguageManager
    @ObservedObject private var logStore = LogStore.shared
    @State private var showLogs = false
    @State private var tempFileCount: Int?
    @State private var isCleaningTemp = false

    /// 语言下拉框的双向绑定。
    ///
    /// 选中某项时调用 `LanguageManager.setLanguage`，它会同步系统语言偏好，
    /// 从而让 `Bundle` 的资源查找随之改变，界面文案即时刷新。
    private var languageBinding: Binding<AppLanguage?> {
        Binding(
            get: { languageManager.current },
            set: { languageManager.setLanguage($0) }
        )
    }

    var body: some View {
        Form {
            // 界面语言
            Section {
                Picker(L10n.text("settings.interfaceLanguage"), selection: languageBinding) {
                    Text(L10n.text("settings.languageFollowSystem")).tag(AppLanguage?.none)
                    ForEach(AppLanguage.allCases.sorted { $0.sortOrder < $1.sortOrder }) { lang in
                        Text(lang.displayName).tag(AppLanguage?.some(lang))
                    }
                }
                .pickerStyle(.menu)
            }

            // AI 服务商配置
            //
            // 协议层一直是 OpenAI 兼容的，因此「换服务商」只是换地址与模型名，
            // 这里显式把服务商列出来，并支持探测本机模型（Ollama 等）。
            Section {
                Picker(L10n.text("settings.aiProvider"), selection: Binding(
                    get: { viewModel.llmProvider },
                    set: { viewModel.selectLLMProvider($0) }
                )) {
                    ForEach(LLMProvider.allCases) { provider in
                        Text(provider.displayName).tag(provider)
                    }
                }
                .pickerStyle(.menu)

                if viewModel.llmProvider.allowsCustomEndpoint {
                    TextField(L10n.text("label.apiBaseUrl"), text: $viewModel.llmBaseURL)
                } else {
                    HStack {
                        Text(L10n.text("label.apiBaseUrl"))
                            .font(.caption)
                            .foregroundStyle(.secondary)
                        Text(viewModel.llmBaseURL)
                            .font(.caption)
                            .lineLimit(1)
                            .truncationMode(.middle)
                    }
                }

                HStack {
                    TextField(L10n.text("label.model"), text: $viewModel.llmModel)
                        .help(L10n.text("settings.defaultModelHint"))
                    Button(L10n.text("settings.probeModels")) {
                        Task { await viewModel.probeAvailableModels() }
                    }
                    .disabled(viewModel.isProbingModels)
                }

                if !viewModel.llmAvailableModels.isEmpty {
                    Picker(L10n.text("settings.availableModels"), selection: $viewModel.llmModel) {
                        ForEach(viewModel.llmAvailableModels, id: \.self) { name in
                            Text(name).tag(name)
                        }
                    }
                }

                if viewModel.llmProvider.requiresAPIKey {
                    let keyURL = viewModel.llmProvider.apiKeyURL
                    if !keyURL.isEmpty, let url = URL(string: keyURL) {
                        Link(L10n.text("action.getApiKey"), destination: url)
                    }
                    SecureField(
                        viewModel.isLLMConfigured ? L10n.text("label.apiKeySaved") : L10n.text("label.apiKey"),
                        text: $viewModel.llmAPIKeyInput
                    )
                }

                HStack {
                    Button(L10n.text("action.save")) { viewModel.saveLLMSettings() }
                    if viewModel.llmProvider.requiresAPIKey {
                        Button(L10n.text("action.clearKey"), role: .destructive) { viewModel.clearLLMAPIKey() }
                    }
                }
                HStack {
                    Image(systemName: viewModel.isLLMConfigured ? "checkmark.circle.fill" : "xmark.circle.fill")
                        .foregroundStyle(viewModel.isLLMConfigured ? .green : .secondary)
                    Text(viewModel.isLLMConfigured ? L10n.text("settings.deepSeekConfigured") : L10n.text("settings.notConfigured"))
                        .font(.caption)
                }
                Text(L10n.text("settings.aiKeyHint"))
                    .font(.caption)
                    .foregroundStyle(.secondary)
            } header: {
                Text(L10n.text("settings.aiTitle"))
            }

            // 离线工具链
            Section {
                Text(L10n.text("settings.bundledToolsHint"))
                    .font(.caption)
                    .foregroundStyle(.secondary)

                ForEach(Array(viewModel.toolReport.enumerated()), id: \.offset) { _, item in
                    HStack {
                        Image(systemName: item.available ? "checkmark.circle.fill" : "xmark.circle.fill")
                            .foregroundStyle(item.available ? .green : .red)
                        VStack(alignment: .leading) {
                            Text(item.tool.name)
                            if let path = item.path {
                                Text(path)
                                    .font(.caption2)
                                    .foregroundStyle(.secondary)
                                    .lineLimit(1)
                            }
                        }
                    }
                }

                if !viewModel.isOfficeAutomationAvailable {
                    VStack(alignment: .leading, spacing: 4) {
                        Text(L10n.text("office.backendsUnavailable"))
                            .font(.caption)
                            .foregroundStyle(.orange)
                        Text(L10n.text("office.backendsUnavailableBody"))
                            .font(.caption2)
                            .foregroundStyle(.secondary)
                    }
                }
            } header: {
                Text(L10n.text("settings.offlineToolchain"))
            }

            // v0.5.0：存储与卸载说明
            Section {
                storageRow(
                    icon: "shippingbox.fill", color: .blue,
                    title: "内置工具",
                    detail: "随 App 一起安装在 PDFConverter.app 包内部，不写入系统目录。"
                )
                storageRow(
                    icon: "trash.circle.fill", color: .green,
                    title: "卸载方式",
                    detail: "把 PDFConverter.app 拖入废纸篓即彻底删除，无任何系统残留、无 Launch Agent、无后台服务。"
                )
                storageRow(
                    icon: "key.fill", color: .orange,
                    title: "钥匙串",
                    detail: "仅当你配置过 DeepSeek 时存在一条 API Key。可在上方「清除 Key」按钮删除。"
                )

                // 临时文件 + 一键清理
                HStack {
                    Image(systemName: "clock.arrow.circlepath")
                        .foregroundStyle(.purple)
                        .frame(width: 20)
                    VStack(alignment: .leading, spacing: 2) {
                        Text(L10n.text("settings.tempFiles"))
                            .font(.callout)
                        Text(tempSummary)
                            .font(.caption2)
                            .foregroundStyle(.secondary)
                    }
                    Spacer()
                    Button {
                        cleanTempFiles()
                    } label: {
                        if isCleaningTemp {
                            ProgressView()
                                .controlSize(.small)
                        } else {
                            Text(L10n.text("action.cleanNow"))
                        }
                    }
                    .buttonStyle(.bordered)
                    .controlSize(.small)
                    .disabled(isCleaningTemp)
                }
            } header: {
                Text(L10n.text("settings.storageAndUninstall"))
            }

            // v0.4.5：日志查看器入口
            Section {
                HStack {
                    Text(L10n.text("settings.logCount", logStore.entries.count))
                        .font(.caption)
                        .foregroundStyle(.secondary)
                    Spacer()
                    Button(L10n.text("action.viewLogs")) {
                        showLogs = true
                    }
                    Button(L10n.text("action.openConsole")) {
                        AppLogger.shared.revealLogFileInFinder()
                    }
                    .help(L10n.text("settings.logSystemHint"))
                }
            } header: {
                Text(L10n.text("settings.debugLogs"))
            }

            // 分发信息
            Section {
                LabeledContent("渠道", value: "直接分发（非 Mac App Store）")
                LabeledContent("沙盒", value: "已关闭，可调用捆绑 CLI")
                LabeledContent("版本", value: appVersion)
            } header: {
                Text(L10n.text("settings.about"))
            }
        }
        .formStyle(.grouped)
        .frame(width: 560, height: 640)
        .sheet(isPresented: $showLogs) {
            LogViewerSheet(isPresented: $showLogs)
        }
        .onAppear { refreshTempCount() }
    }

    // MARK: - 临时文件管理

    private var tempSummary: String {
        guard let count = tempFileCount else {
            return "位于系统临时目录（$TMPDIR/PDFConverter/），macOS 会自动清理。"
        }
        if count == 0 {
            return "当前无残留（0 项）。macOS 也会定期自动清理该目录。"
        }
        return "当前有 \(count) 个历史任务目录。macOS 重启时也会自动清理。"
    }

    private func refreshTempCount() {
        tempFileCount = TempCleaner.countLeftoverJobs()
    }

    private func cleanTempFiles() {
        isCleaningTemp = true
        Task {
            let removed = TempCleaner.cleanAll()
            await MainActor.run {
                isCleaningTemp = false
                tempFileCount = TempCleaner.countLeftoverJobs()
                ErrorCenter.shared.reportInfo(
                    removed > 0 ? "已清理 \(removed) 个临时任务目录" : "没有需要清理的临时文件"
                )
            }
        }
    }

    // MARK: - 行组件

    @ViewBuilder
    private func storageRow(icon: String, color: Color, title: String, detail: String) -> some View {
        HStack(alignment: .top, spacing: 10) {
            Image(systemName: icon)
                .foregroundStyle(color)
                .frame(width: 20)
            VStack(alignment: .leading, spacing: 2) {
                Text(title)
                    .font(.callout)
                Text(detail)
                    .font(.caption2)
                    .foregroundStyle(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
            }
        }
        .padding(.vertical, 2)
    }

    /// 对用户展示的版本号。
    ///
    /// 读 `Bundle.main` 的 `CFBundleShortVersionString` —— 它由 pbxproj 的
    /// `MARKETING_VERSION` 注入 Info.plist，是打包进 App 的真实版本。
    /// 不用 Core 包的常量，因为那是 package 层面的声明，
    /// 与最终打包产物未必一致（历史上就漂移过：Release 是 v0.5.2，
    /// App 里却显示 0.1.0）。
    private var appVersion: String {
        Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String
            ?? PDFConverterCore.CoreInfo.version
    }

}

/// v0.5.0：临时文件清理工具。
///
/// 转换过程的中间文件存放在 `$TMPDIR/PDFConverter/<job-uuid>/`，
/// JobOrchestrator 在任务结束时会自动删除自己的工作目录；
/// 但如果 App 意外退出（崩溃/强杀），可能留下残留。
/// macOS 重启会清空整个 TMPDIR，这里提供手动立即清理的入口。
enum TempCleaner {
    static var tempRoot: URL {
        FileManager.default.temporaryDirectory
            .appendingPathComponent("PDFConverter", isDirectory: true)
    }

    /// 统计残留的任务工作目录数量（不存在时返回 0）
    static func countLeftoverJobs() -> Int {
        let fm = FileManager.default
        guard let items = try? fm.contentsOfDirectory(
            at: tempRoot, includingPropertiesForKeys: nil
        ) else { return 0 }
        return items.count
    }

    /// 清理所有残留目录，返回删除的数量
    @discardableResult
    static func cleanAll() -> Int {
        let fm = FileManager.default
        guard let items = try? fm.contentsOfDirectory(at: tempRoot, includingPropertiesForKeys: nil) else {
            return 0
        }
        var removed = 0
        for item in items {
            if (try? fm.removeItem(at: item)) != nil {
                removed += 1
            }
        }
        return removed
    }
}

/// 日志查看器 Sheet。
struct LogViewerSheet: View {
    @Binding var isPresented: Bool
    @ObservedObject private var logStore = LogStore.shared
    @State private var filterLevel: AppLogger.LogEntry.LogLevel?
    @State private var searchText: String = ""

    var filteredEntries: [AppLogger.LogEntry] {
        logStore.entries.filter { entry in
            // 过滤级别
            if let level = filterLevel, entry.level != level { return false }
            // 搜索关键字
            if !searchText.isEmpty {
                let inMessage = entry.message.localizedCaseInsensitiveContains(searchText)
                let inMetadata = entry.metadata.values.contains { $0.localizedCaseInsensitiveContains(searchText) }
                if !inMessage && !inMetadata { return false }
            }
            return true
        }.reversed() // 最新的在最上面
    }

    var body: some View {
        VStack(spacing: 0) {
            HStack {
                Text(L10n.text("settings.appLogTitle", logStore.entries.count))
                    .font(.headline)
                Spacer()
                Picker("", selection: $filterLevel) {
                    Text(L10n.text("filter.all")).tag(AppLogger.LogEntry.LogLevel?.none)
                    Text("🔵 Info").tag(AppLogger.LogEntry.LogLevel?.some(.info))
                    Text("🟠 Warning").tag(AppLogger.LogEntry.LogLevel?.some(.warning))
                    Text("🔴 Error").tag(AppLogger.LogEntry.LogLevel?.some(.error))
                    Text("⚫ Debug").tag(AppLogger.LogEntry.LogLevel?.some(.debug))
                }
                .pickerStyle(.menu)
                .frame(width: 140)
            }
            .padding()

            HStack {
                Image(systemName: "magnifyingglass").foregroundStyle(.secondary)
                TextField(L10n.text("settings.searchLogsPlaceholder"), text: $searchText)
                    .textFieldStyle(.roundedBorder)
                if !searchText.isEmpty {
                    Button {
                        searchText = ""
                    } label: {
                        Image(systemName: "xmark.circle.fill")
                    }
                    .buttonStyle(.borderless)
                }
            }
            .padding(.horizontal)

            Divider()

            ScrollView {
                LazyVStack(alignment: .leading, spacing: 0) {
                    if filteredEntries.isEmpty {
                        VStack(spacing: 8) {
                            Image(systemName: "doc.text.magnifyingglass")
                                .font(.largeTitle)
                                .foregroundStyle(.secondary)
                            Text(searchText.isEmpty ? "暂无日志" : "无匹配日志")
                                .font(.headline)
                                .foregroundStyle(.secondary)
                        }
                        .frame(maxWidth: .infinity)
                        .padding(40)
                    } else {
                        ForEach(filteredEntries) { entry in
                            LogRow(entry: entry)
                        }
                    }
                }
            }
            .frame(maxHeight: 500)

            Divider()

            HStack {
                Button(L10n.text("action.clearBuffer")) {
                    logStore.clear()
                }
                Button(L10n.text("action.copyAll")) {
                    let text = AppLogger.shared.exportAsString()
                    NSPasteboard.general.clearContents()
                    NSPasteboard.general.setString(text, forType: .string)
                }
                Spacer()
                Button(L10n.text("action.close")) { isPresented = false }
                    .keyboardShortcut(.defaultAction)
            }
            .padding()
        }
        .frame(width: 720, height: 560)
    }
}

/// 单条日志行
struct LogRow: View {
    let entry: AppLogger.LogEntry

    var body: some View {
        VStack(alignment: .leading, spacing: 2) {
            HStack {
                Text(entry.timestamp.formatted(date: .omitted, time: .standard))
                    .font(.system(.caption2, design: .monospaced))
                    .foregroundStyle(.secondary)
                    .frame(width: 70, alignment: .leading)
                Text(entry.level.rawValue.uppercased())
                    .font(.system(.caption2, design: .monospaced))
                    .foregroundStyle(levelColor(entry.level))
                    .frame(width: 60, alignment: .leading)
                Text(entry.message)
                    .font(.system(.caption, design: .monospaced))
                    .textSelection(.enabled)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
            if !entry.metadata.isEmpty {
                HStack {
                    Spacer().frame(width: 70 + 60 + 16)
                    Text(entry.metadata.map { "\($0.key): \($0.value)" }.joined(separator: " · "))
                        .font(.system(.caption2, design: .monospaced))
                        .foregroundStyle(.tertiary)
                        .textSelection(.enabled)
                        .lineLimit(2)
                }
            }
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 4)
        .background(Color.gray.opacity(0.04))
        .overlay(
            Rectangle()
                .frame(height: 1)
                .foregroundStyle(Color.gray.opacity(0.1)),
            alignment: .bottom
        )
    }

    private func levelColor(_ level: AppLogger.LogEntry.LogLevel) -> Color {
        switch level {
        case .debug: return .secondary
        case .info: return .blue
        case .warning: return .orange
        case .error: return .red
        }
    }
}
