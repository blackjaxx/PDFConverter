import SwiftUI
import PDFKit
import PDFConverterCore

/// PDF / 图片预览面板。
///
/// ## 为什么需要它
///
/// 此前应用**完全没有预览能力**——全仓找不到 `PDFView` / `PDFThumbnailView`。
/// 后果是用户无法在转换前确认「转的是不是我要的那几页」、
/// 转换后无法确认「OCR 效果如何」「压缩后还能不能看」，
/// 只能来回切换到别的 App 查看。缺预览的转换工具，实用性会被大幅削弱。
///
/// ## 实现方式
///
/// - **PDF**：`PDFView`（PDFKit 原生控件），自动缩放、单页连续滚动。
///   它自带缩放、翻页、搜索等能力，比自己画一套划算得多。
/// - **图片**：直接用 `Image` 显示原图。
///
/// 判定逻辑（哪些文件能预览、PDF 有几页）在核心包的 ``PreviewSupport`` 里，
/// 那里有单元测试覆盖；本文件只负责渲染。
struct PDFPreviewView: View {
    /// 要预览的文件；nil 表示不显示预览
    let url: URL?

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            header
            content
        }
        .padding(12)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(RoundedRectangle(cornerRadius: 8).fill(Color(nsColor: .controlBackgroundColor)))
    }

    private var header: some View {
        HStack(spacing: 6) {
            Image(systemName: "eye")
                .foregroundStyle(.tint)
                .font(.caption)
            Text(url.map { PreviewSupport.subtitle(for: $0) } ?? L10n.text("preview.title"))
                .font(.caption)
                .lineLimit(1)
                .truncationMode(.middle)
            Spacer()
        }
    }

    @ViewBuilder
    private var content: some View {
        if let url {
            if url.pathExtension.lowercased() == "pdf" {
                PDFKitPreview(url: url)
                    .id(url)
                    .frame(minHeight: 260)
            } else {
                ImagePreview(url: url)
                    .id(url)
                    .frame(minHeight: 260)
            }
        } else {
            Text(L10n.text("preview.empty"))
                .font(.caption)
                .foregroundStyle(.secondary)
                .frame(maxWidth: .infinity, minHeight: 120)
        }
    }
}

/// 用 PDFKit 的 `PDFView` 渲染 PDF。
///
/// 用 `.id(url)` 强制在切换文件时重建视图——否则 `PDFView` 会保留上一个文档，
/// 用户会看到「文件名是 A、内容却是 B」的错位。
private struct PDFKitPreview: NSViewRepresentable {
    let url: URL

    func makeNSView(context: Context) -> PDFView {
        let view = PDFView()
        view.autoScales = true
        view.displayMode = .singlePageContinuous
        view.displayDirection = .vertical
        view.backgroundColor = NSColor.textBackgroundColor
        view.document = PDFDocument(url: url)
        return view
    }

    func updateNSView(_ nsView: PDFView, context: Context) {
        // 文档不一致时重新载入（SwiftUI 复用同一个 NSView 的场景）
        if nsView.document?.documentURL != url {
            nsView.document = PDFDocument(url: url)
        }
    }
}

/// 图片预览。
private struct ImagePreview: View {
    let url: URL

    var body: some View {
        Group {
            if let image = NSImage(contentsOf: url) {
                Image(nsImage: image)
                    .resizable()
                    .aspectRatio(contentMode: .fit)
                    .frame(maxWidth: .infinity, maxHeight: 320)
            } else {
                Text(L10n.text("preview.cannotRender"))
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }
        }
    }
}
