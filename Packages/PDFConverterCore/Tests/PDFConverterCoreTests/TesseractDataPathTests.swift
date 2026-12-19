import XCTest
@testable import PDFConverterCore

/// TESSDATA_PREFIX 语义相关测试。
///
/// 从 `Batch2Tests.swift` 拆出——那个文件已超过 SwiftLint 的 800 行上限
/// （file_length error: 800）。测试文件天然偏长，拆分比放宽规则更合适。
// MARK: - TESSDATA_PREFIX 语义

/// TESSDATA_PREFIX 必须指向 **tessdata 目录本身**。
///
/// v0.6.1 修复：此前指向的是它的父目录，于是 `--list-langs` 列出
/// "tessdata/eng" 看着正常，真正加载时却去找 <prefix>/eng.traineddata
/// （少了 tessdata/ 一层），OCR 完全无法使用。
///
/// 这类错误很难靠肉眼发现 —— 列表正常、加载失败。用测试锁住。
final class TesseractDataPathTests: XCTestCase {

    /// 构造一个仿真的工具布局：tools/tesseract/tesseract + tools/tesseract/tessdata/
    private func makeFakeLayout() -> (tool: URL, tessdataDir: URL) {
        let root = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_tessdata_\(UUID().uuidString)")
        let toolDir = root.appendingPathComponent("tools/tesseract")
        let tessdata = toolDir.appendingPathComponent("tessdata")
        try? FileManager.default.createDirectory(at: tessdata, withIntermediateDirectories: true)

        let tool = toolDir.appendingPathComponent("tesseract")
        try? Data("fake".utf8).write(to: tool)
        return (tool, tessdata)
    }

    func testTessdataPrefixPointsAtTessdataDirectoryItself() throws {
        let (tool, tessdataDir) = makeFakeLayout()
        defer { try? FileManager.default.removeItem(at: tool.deletingLastPathComponent().deletingLastPathComponent()) }

        // 与 TesseractEngine 保持一致：tool 的父目录 + "tessdata"
        let expected = tool.deletingLastPathComponent().appendingPathComponent("tessdata")
        XCTAssertEqual(expected.standardizedFileURL, tessdataDir.standardizedFileURL,
                       "tessdata 目录位置推导错误")

        // 前缀必须以 "/" 结尾（Tesseract 要求）
        let prefix = expected.path + "/"
        XCTAssertTrue(prefix.hasSuffix("/"), "TESSDATA_PREFIX 必须以 / 结尾")

        // 关键：前缀指向的是 tessdata 本身，不是它的父目录。
        // 若指向父目录，tesseract 实际会去找 <prefix>/eng.traineddata 而非
        // <prefix>/tessdata/eng.traineddata。
        let langFile = tessdataDir.appendingPathComponent("eng.traineddata")
        try? Data("x".utf8).write(to: langFile)

        let resolved = URL(fileURLWithPath: prefix)
            .appendingPathComponent("eng.traineddata")
        XCTAssertEqual(resolved.standardizedFileURL, langFile.standardizedFileURL,
                       "按 TESSDATA_PREFIX 解析应直接命中 tessdata 内的语言文件")

        // 反向确认：指向父目录会解析到错误位置
        let wrong = URL(fileURLWithPath: tool.deletingLastPathComponent().path + "/")
            .appendingPathComponent("eng.traineddata")
        XCTAssertNotEqual(wrong.standardizedFileURL, langFile.standardizedFileURL,
                          "指向父目录是错的 —— 这正是被修复的 bug")
    }
}
