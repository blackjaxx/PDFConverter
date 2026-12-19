import Foundation
import PDFKit

/// 预览支持 —— 判定「哪些文件可以预览」并读取 PDF 的页数。
///
/// 为什么放在核心包而不是 App 层？
/// - 这些判定有明确规则（按扩展名 + 实际能否打开），需要被测试锁定；
///   放进 App 层就只能在真机上人工验证。
/// - Web 端有等价的判定需求（能否渲染缩略图），语义可以对照。
///
/// 桌面版的预览界面本身仍在 App 层（`PDFConverter/Views/PDFPreviewView.swift`），
/// 因为它依赖 SwiftUI 与 PDFView。
public enum PreviewSupport {
    /// 可以预览的文件扩展名。
    ///
    /// PDF 由 PDFKit 渲染；图片直接显示原图。
    /// 其余格式（Office、压缩包等）没有轻量的内嵌预览方式，
    /// 因此不提供预览入口——与其显示一个空白框，不如明确不显示。
    public static let previewableExtensions: Set<String> = [
        "pdf", "png", "jpg", "jpeg", "tif", "tiff", "gif", "bmp", "webp", "heic"
    ]

    /// 判断某个文件是否可以预览。
    ///
    /// - Parameter url: 文件 URL
    /// - Returns: 扩展名在允许列表内时返回 true
    public static func isPreviewable(_ url: URL) -> Bool {
        previewableExtensions.contains(url.pathExtension.lowercased())
    }

    /// 读取 PDF 的页数。
    ///
    /// - Parameter url: PDF 文件 URL
    /// - Returns: 页数；文件打不开或不是 PDF 时返回 nil
    public static func pageCount(of url: URL) -> Int? {
        guard url.pathExtension.lowercased() == "pdf" else { return nil }
        guard let doc = PDFDocument(url: url) else { return nil }
        return doc.pageCount
    }

    /// 预览标题：文件名 + 页数信息。
    ///
    /// - Parameter url: 文件 URL
    /// - Returns: 例如「报告.pdf · 12 页」
    public static func subtitle(for url: URL) -> String {
        guard let count = pageCount(of: url) else {
            return url.lastPathComponent
        }
        return "\(url.lastPathComponent) · \(count) 页"
    }
}
