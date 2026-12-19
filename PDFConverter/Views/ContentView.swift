import SwiftUI
import PDFConverterCore

/// 主界面 - v0.4.9 重构版
///
/// 使用 macOS HIG 推荐的多窗格布局：
/// ```
/// ┌──────────────────────────────────────────┐
/// │ NavigationSplitView                       │
/// │ ┌─────────┬──────────────────────────┐    │
/// │ │ Sidebar  │ 主区域                    │    │
/// │ │          │ ├─ 顶部 toolbar          │    │
/// │ │ 分类选择  │ ├─ ConversionPanelView   │    │
/// │ │          │ ↕ 可拖拽 splitter        │    │
/// │ │          │ ├─ JobQueueView (右 dock)│    │
/// │ └─────────┴──────────────────────────┘    │
/// └──────────────────────────────────────────┘
/// ```
///
/// 关键改进：
/// 1. **HSplitView + 可拖拽 splitter** - 用户可调整转换面板和任务队列的宽度
/// 2. **顶部工具栏** - 「开始转换」按钮和批量操作移到顶部，不再滚动
/// 3. **自动适配紧凑模式** - 窗口很窄时任务队列可被隐藏
struct ContentView: View {
    @EnvironmentObject private var viewModel: AppViewModel
    @ObservedObject private var errorCenter = ErrorCenter.shared
    @State private var columnVisibility: NavigationSplitViewVisibility = .all

    var body: some View {
        NavigationSplitView(columnVisibility: $columnVisibility) {
            SidebarView()
                .navigationSplitViewColumnWidth(
                    min: 180,
                    ideal: 220,
                    max: 320
                )
        } detail: {
            // v0.5.2 关键修复：详情列不能再用 VStack{横幅 + HSplitView} 包裹。
            // macOS 26+（Liquid Glass）下，「固定高度横幅 + 可无限扩展的
            // HSplitView」组合会使窗口标题栏条带在侧边栏列表滚动时塌陷，
            // 列表行随之全出血绘制到红绿灯区域（用户实测的布局重叠）。
            // 修复：HSplitView 直接作为 detail 根，错误横幅改为 overlay 悬浮层。
            HSplitView {
                ConversionPanelView()
                    .frame(minWidth: 360, idealWidth: 480)
                    .layoutPriority(1)

                JobQueueView()
                    .frame(
                        minWidth: 280,
                        idealWidth: 340,
                        maxWidth: 480
                    )
                    .layoutPriority(0)
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
        }
        .overlay(alignment: .top) {
            ErrorBannerList(center: errorCenter)
        }
        .navigationTitle(viewModel.selectedType.displayName)
        .navigationSubtitle(viewModel.engineLabel(for: viewModel.selectedType))
        .toolbar {
            ToolbarItemGroup(placement: .primaryAction) {
                // v0.4.9：开始转换按钮移到顶部工具栏
                Button {
                    viewModel.enqueueConversion()
                } label: {
                    Label(L10n.text("action.startConvert"), systemImage: "play.fill")
                }
                .keyboardShortcut(.return, modifiers: .command)
                .disabled(viewModel.inputURLs.isEmpty || viewModel.needsDeepSeekConfiguration)
                .help(L10n.text("tip.addAllToQueue"))

                // 批量任务操作
                Menu {
                    Button(L10n.text("action.clearCompleted")) {
                        Task { await viewModel.clearCompletedJobs() }
                    }
                    .disabled(!viewModel.hasJobsInState(.completed, .failed, .cancelled))

                    Button(L10n.text("action.clearAll"), role: .destructive) {
                        Task { await viewModel.clearAllJobs() }
                    }
                    .disabled(viewModel.jobs.isEmpty)
                } label: {
                    Label(L10n.text("section.taskActions"), systemImage: "checklist")
                }
                .help(L10n.text("tip.taskActions"))
            }
        }
        .sheet(isPresented: $viewModel.showOfficeInstallSheet) {
            OfficeInstallSheet(isPresented: $viewModel.showOfficeInstallSheet)
        }
    }
}

/// v0.4.9：转换面板 - 顶部 toolbar 在 ContentView，「开始转换」按钮已移走
/// 其他布局保持一致
struct ConversionPanelView: View {
    @EnvironmentObject private var viewModel: AppViewModel
    @State private var showResetConfirm = false

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 18) {
                // 标题 + 重置按钮（标题 + 描述，更清晰）
                HStack(alignment: .firstTextBaseline) {
                    VStack(alignment: .leading, spacing: 4) {
                        Text(viewModel.selectedType.displayName)
                            .font(.title2.bold())
                        Text(L10n.text("label.engine", viewModel.engineLabel(for: viewModel.selectedType)))
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                    Spacer()
                    Button {
                        showResetConfirm = true
                    } label: {
                        Label(L10n.text("action.reset"), systemImage: "arrow.counterclockwise")
                            .labelStyle(.titleAndIcon)
                            .font(.caption)
                    }
                    .buttonStyle(.bordered)
                    .help(L10n.text("tip.resetPanel"))
                }

                if viewModel.needsDeepSeekConfiguration {
                    HStack(spacing: 8) {
                        Image(systemName: "exclamationmark.triangle.fill")
                            .foregroundStyle(.orange)
                        Text(L10n.text("error.missingDeepSeekKey"))
                            .font(.caption)
                    }
                    .padding(10)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(RoundedRectangle(cornerRadius: 8).fill(Color.orange.opacity(0.12)))
                }

                DropZoneView()

                if !viewModel.inputURLs.isEmpty {
                    FileListView(
                        urls: viewModel.inputURLs,
                        selectedURL: viewModel.previewURL,
                        onSelect: { url in viewModel.selectPreview(url) },
                        onRemove: { url in viewModel.removeInputURL(url) },
                        onClearAll: { viewModel.clearInputURLs() }
                    )

                    // 预览面板：点击文件列表里的文件名即可预览
                    PDFPreviewView(url: viewModel.previewURL)
                }

                ConversionOptionsView(onReset: { viewModel.resetCurrentParameters() })

                // 输出文件夹区域
                HStack(spacing: 8) {
                    Image(systemName: "folder")
                        .foregroundStyle(.secondary)
                        .frame(width: 16)
                    Text(L10n.text("label.outputFolder"))
                        .font(.caption)
                        .foregroundStyle(.secondary)
                    Spacer()
                    if let dir = viewModel.outputDirectory {
                        Text(dir.path)
                            .lineLimit(1)
                            .truncationMode(.middle)
                            .font(.caption)
                            .foregroundStyle(.secondary)
                            .help(dir.path)
                        Button {
                            viewModel.clearOutputDirectory()
                        } label: {
                            Image(systemName: "xmark.circle.fill")
                                .foregroundStyle(.secondary)
                        }
                        .buttonStyle(.borderless)
                        .help(L10n.text("tip.resetOutputFolder"))
                    } else {
                        Text(L10n.text("label.outputFolderDefault"))
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                    Button {
                        viewModel.pickOutputDirectory()
                    } label: {
                        Text(L10n.text("action.choose"))
                    }
                    .buttonStyle(.bordered)
                    .controlSize(.small)
                }
                .padding(.vertical, 6)
            }
            .padding(20)
        }
        .confirmationDialog(
            L10n.text("confirm.resetTitle"),
            isPresented: $showResetConfirm,
            titleVisibility: .visible
        ) {
            Button(L10n.text("action.reset"), role: .destructive) {
                viewModel.resetConversionPanel()
            }
            Button(L10n.text("action.cancel"), role: .cancel) {}
        } message: {
            Text(L10n.text("confirm.resetBody"))
        }
    }
}

/// v0.4.9 文件列表：色彩更柔和、间距更紧凑
struct FileListView: View {
    let urls: [URL]
    /// 当前正在预览的文件（用于高亮）
    var selectedURL: URL?
    /// 点击文件名时的回调
    var onSelect: ((URL) -> Void)?
    let onRemove: (URL) -> Void
    let onClearAll: () -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack {
                Text(L10n.text("label.selectedFiles", urls.count))
                    .font(.headline)
                Spacer()
                Button {
                    onClearAll()
                } label: {
                    Label(L10n.text("action.clear"), systemImage: "trash")
                        .labelStyle(.iconOnly)
                        .font(.caption)
                }
                .buttonStyle(.borderless)
                .help(L10n.text("confirm.clearFilesTitle"))
            }
            ForEach(urls, id: \.path) { url in
                HStack(spacing: 6) {
                    Image(systemName: "doc.fill")
                        .foregroundStyle(.tint)
                        .font(.caption)
                    Text(url.lastPathComponent)
                        .font(.callout)
                        .lineLimit(1)
                        .truncationMode(.middle)
                        .help(url.path)
                    Spacer()
                    Button {
                        onRemove(url)
                    } label: {
                        Image(systemName: "minus.circle.fill")
                    }
                    .buttonStyle(.borderless)
                    .help(L10n.text("tip.removeFromList"))
                }
                .padding(.vertical, 2)
                .padding(.horizontal, 4)
                .background(
                    RoundedRectangle(cornerRadius: 4)
                        .fill(selectedURL == url ? Color.accentColor.opacity(0.16) : Color.clear)
                )
                .contentShape(Rectangle())
                .onTapGesture {
                    guard let onSelect else { return }
                    onSelect(url)
                }
                .help(L10n.text("tip.previewFile"))
            }
        }
        .padding(12)
        .background(RoundedRectangle(cornerRadius: 8).fill(Color(nsColor: .controlBackgroundColor)))
    }
}

struct OfficeInstallSheet: View {
    @Binding var isPresented: Bool

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack {
                Image(systemName: "doc.badge.gearshape")
                    .font(.title)
                    .foregroundStyle(.tint)
                Text(L10n.text("office.installTitle"))
                    .font(.title2.bold())
            }

            Text(L10n.text("office.installBody"))
                .foregroundStyle(.secondary)

            VStack(alignment: .leading, spacing: 10) {
                installOptionRow(
                    icon: "checkmark.seal.fill", iconColor: .green,
                    title: "Microsoft Office 365", subtitle: "原生导出，质量最高",
                    detail: "如果已安装 Microsoft Word/Excel/PowerPoint，\n应用会自动调用它们，无需额外操作。"
                )
                installOptionRow(
                    icon: "doc.text.fill", iconColor: .blue,
                    title: "Apple iWork（Pages/Numbers/Keynote）", subtitle: "系统自带，免费",
                    detail: "如果已安装 iWork 套件，应用会自动调用它们。"
                )
                installOptionRow(
                    icon: "arrow.down.circle.fill", iconColor: .orange,
                    title: "LibreOffice", subtitle: "免费开源，约 300MB",
                    detail: "如果未安装任何 Office 软件，可下载 LibreOffice。\n终端命令：brew install --cask libreoffice",
                    action: {
                        Button(L10n.text("action.openDownloadPage")) {
                            if let url = URL(string: "https://www.libreoffice.org/download/") {
                                NSWorkspace.shared.open(url)
                            }
                        }
                        .buttonStyle(.borderedProminent)
                    }
                )
            }

            Divider()

            HStack {
                Spacer()
                Button(L10n.text("action.close")) { isPresented = false }
                    .keyboardShortcut(.defaultAction)
            }
        }
        .padding(24)
        .frame(width: 560, height: 540)
    }

    @ViewBuilder
    private func installOptionRow<Content: View>(
        icon: String, iconColor: Color,
        title: String, subtitle: String,
        detail: String,
        @ViewBuilder action: () -> Content = { EmptyView() }
    ) -> some View {
        HStack(alignment: .top, spacing: 12) {
            Image(systemName: icon)
                .font(.title2)
                .foregroundStyle(iconColor)
                .frame(width: 28)
            VStack(alignment: .leading, spacing: 4) {
                HStack {
                    Text(title).font(.headline)
                    Text(subtitle).font(.caption).foregroundStyle(.secondary)
                }
                Text(detail)
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
                if Content.self != EmptyView.self {
                    action()
                }
            }
        }
        .padding(10)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(RoundedRectangle(cornerRadius: 8).fill(Color(nsColor: .controlBackgroundColor)))
    }
}
