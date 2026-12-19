import XCTest
import PDFKit
import AppKit
@testable import PDFConverterCore

/// 预览支持的判定测试。
///
/// 预览本身是 App 层的 UI，但「能不能预览」「有几页」这些判定放在核心包，
/// 因为它们有明确规则、值得被测试锁定——否则只能靠人工点开验证。
final class PreviewSupportTests: XCTestCase {

    private func makeTempDir() throws -> URL {
        let dir = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_preview_\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        return dir
    }

    /// 造一份 3 页的 PDF。
    private func makePDF(pageCount: Int, in dir: URL, name: String = "a.pdf") throws -> URL {
        let doc = PDFDocument()
        for _ in 0..<pageCount {
            let ctx = CGContext(
                data: nil, width: 200, height: 200,
                bitsPerComponent: 8, bytesPerRow: 0,
                space: CGColorSpaceCreateDeviceRGB(),
                bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
            )!
            ctx.setFillColor(CGColor(gray: 1, alpha: 1))
            ctx.fill(CGRect(x: 0, y: 0, width: 200, height: 200))
            let image = NSImage(cgImage: ctx.makeImage()!, size: NSSize(width: 200, height: 200))
            guard let page = PDFPage(image: image) else { throw XCTSkip("无法创建测试页") }
            doc.insert(page, at: doc.pageCount)
        }
        let url = dir.appendingPathComponent(name)
        XCTAssertTrue(doc.write(to: url))
        return url
    }

    /// PDF 与常见图片可预览。
    func testPreviewableExtensions() {
        let dir = try? makeTempDir()
        defer { if let dir { try? FileManager.default.removeItem(at: dir) } }
        guard let dir else { return }

        XCTAssertTrue(PreviewSupport.isPreviewable(dir.appendingPathComponent("x.pdf")))
        XCTAssertTrue(PreviewSupport.isPreviewable(dir.appendingPathComponent("x.PNG")))
        XCTAssertTrue(PreviewSupport.isPreviewable(dir.appendingPathComponent("x.jpeg")))
        XCTAssertFalse(PreviewSupport.isPreviewable(dir.appendingPathComponent("x.docx")))
        XCTAssertFalse(PreviewSupport.isPreviewable(dir.appendingPathComponent("x.zip")))
        XCTAssertFalse(PreviewSupport.isPreviewable(dir.appendingPathComponent("noext")))
    }

    /// 能读到 PDF 页数。
    func testPageCount() throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let url = try makePDF(pageCount: 3, in: dir)
        XCTAssertEqual(PreviewSupport.pageCount(of: url), 3)
    }

    /// 损坏的 PDF 返回 nil，而不是崩溃。
    func testPageCountOfBrokenFileReturnsNil() throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let url = dir.appendingPathComponent("broken.pdf")
        try Data("%PDF-1.4 broken".utf8).write(to: url)
        XCTAssertNil(PreviewSupport.pageCount(of: url))
    }

    /// 非 PDF 文件没有页数。
    func testPageCountOfNonPDFReturnsNil() throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let url = dir.appendingPathComponent("a.png")
        try Data("not really a png".utf8).write(to: url)
        XCTAssertNil(PreviewSupport.pageCount(of: url))
    }

    /// 副标题带页数信息。
    func testSubtitleIncludesPageCount() throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let url = try makePDF(pageCount: 12, in: dir, name: "报告.pdf")
        let subtitle = PreviewSupport.subtitle(for: url)
        XCTAssertTrue(subtitle.contains("报告.pdf"))
        XCTAssertTrue(subtitle.contains("12"))
    }
}
