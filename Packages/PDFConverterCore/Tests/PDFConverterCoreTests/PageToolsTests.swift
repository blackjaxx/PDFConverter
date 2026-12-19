import XCTest
import PDFKit
import AppKit
@testable import PDFConverterCore

/// 页面组织功能的测试（删除页 / 提取页 / 重排页）。
///
/// 这三个功能补齐了 PDF 工具的页面组织能力，此前项目只能整体合并与整体拆分。
///
/// 测试采用「**页面宽度编码页号**」的技巧：构造 PDF 时让第 i 页的宽度
/// 等于 `200 + i * 20`，读回时用 `page.bounds.width` 反推页号。
/// 相比用颜色或文字做标记，宽度是精确值，不受缩放、抗锯齿、颜色管理影响，
/// 因此断言可以做到严格相等。
final class PageToolsTests: XCTestCase {

    // MARK: - 测试夹具

    /// 第 0 页的基准宽度；第 i 页宽度 = baseWidth + i * pageStride
    private let baseWidth = 200
    private let pageStride = 20
    private let pageHeight = 300

    /// 生成一张纯白图片，用于创建 PDF 页面。
    private func makeBlankImage(width: Int, height: Int) -> NSImage {
        let ctx = CGContext(
            data: nil, width: width, height: height,
            bitsPerComponent: 8, bytesPerRow: 0,
            space: CGColorSpaceCreateDeviceRGB(),
            bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
        )!
        ctx.setFillColor(CGColor(gray: 1, alpha: 1))
        ctx.fill(CGRect(x: 0, y: 0, width: width, height: height))
        let cgImage = ctx.makeImage()!
        return NSImage(cgImage: cgImage, size: NSSize(width: width, height: height))
    }

    /// 构造一份指定页数的 PDF，第 i 页宽度编码页号 i。
    private func makePDF(pageCount: Int, in dir: URL, name: String = "input.pdf") throws -> URL {
        let doc = PDFDocument()
        for i in 0..<pageCount {
            let width = baseWidth + i * pageStride
            let image = makeBlankImage(width: width, height: pageHeight)
            guard let page = PDFPage(image: image) else {
                throw XCTSkip("无法创建测试 PDF 页面")
            }
            doc.insert(page, at: i)
        }
        let url = dir.appendingPathComponent(name)
        XCTAssertTrue(doc.write(to: url), "测试 PDF 写入失败")
        return url
    }

    /// 读回文档中每一页所编码的页号。
    ///
    /// 返回值是「原始页号」序列，而不是页序位置——例如删除第 2 页后，
    /// 产物里有 4 页，编码分别是 `[0, 2, 3, 4]`，表示它们原本是第 1、3、4、5 页。
    private func encodedPageNumbers(of url: URL) throws -> [Int] {
        let doc = PDFDocument(url: url)
        XCTAssertNotNil(doc, "无法打开产物 PDF")
        return (0..<doc!.pageCount).map { index in
            let width = doc!.page(at: index)!.bounds(for: .mediaBox).width
            return Int((width - CGFloat(baseWidth)) / CGFloat(pageStride))
        }
    }

    /// 构造执行一次转换所需的上下文。
    private func makeContext(
        input: URL,
        workDir: URL,
        outputDir: URL,
        type: ConversionType,
        parameters: ConversionParameters = .init()
    ) -> ConversionContext {
        let job = ConversionJob(
            type: type,
            inputURLs: [input],
            outputDirectory: outputDir,
            parameters: parameters
        )
        return ConversionContext(job: job, workDirectory: workDir, toolsRoot: nil)
    }

    private func makeTempDir() throws -> URL {
        let dir = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_pagetools_\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        return dir
    }

    // MARK: - PageSelectionParser

    /// 单个页码。
    func testParseSinglePage() {
        XCTAssertEqual(PageSelectionParser.parse("5"), [5])
    }

    /// 区间展开为闭区间。
    func testParseRange() {
        XCTAssertEqual(PageSelectionParser.parse("1-3"), [1, 2, 3])
    }

    /// 逗号分隔的混合写法。
    func testParseMixedSelection() {
        XCTAssertEqual(PageSelectionParser.parse("1-3,5,8-10"), [1, 2, 3, 5, 8, 9, 10])
    }

    /// 重复页码自动去重，且保留首次出现的位置。
    func testParseDeduplicatesKeepingFirstOccurrence() {
        XCTAssertEqual(PageSelectionParser.parse("3,1,3"), [3, 1])
    }

    /// 起始页大于结束页时自动交换。
    func testParseSwapsReversedRange() {
        XCTAssertEqual(PageSelectionParser.parse("5-2"), [2, 3, 4, 5])
    }

    /// 中文逗号与空格同样可解析。
    func testParseAcceptsChineseSeparators() {
        XCTAssertEqual(PageSelectionParser.parse("1-2，4 6"), [1, 2, 4, 6])
    }

    /// 空输入返回空数组（由引擎层决定是否报错）。
    func testParseEmptyInput() {
        XCTAssertEqual(PageSelectionParser.parse(nil), [])
        XCTAssertEqual(PageSelectionParser.parse(""), [])
        XCTAssertEqual(PageSelectionParser.parse("   "), [])
    }

    /// 非法 token 被忽略，不影响其余合法部分。
    func testParseIgnoresInvalidTokens() {
        XCTAssertEqual(PageSelectionParser.parse("abc,2"), [2])
        XCTAssertEqual(PageSelectionParser.parse("0,-3"), [])
    }

    /// 关键语义：**保持书写顺序**——重排功能依赖这一点。
    func testParsePreservesWrittenOrder() {
        XCTAssertEqual(PageSelectionParser.parse("5,1,3"), [5, 1, 3])
    }

    /// `parseSorted` 则按页码升序——删除 / 提取依赖这一点。
    func testParseSortedReturnsAscending() {
        XCTAssertEqual(PageSelectionParser.parseSorted("5,1,3"), [1, 3, 5])
    }

    // MARK: - 删除页面

    /// 删除中间的一页后，剩余页数正确且页号编码连续。
    func testDeletePagesRemovesSelectedPages() async throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let input = try makePDF(pageCount: 5, in: dir)
        let outDir = dir.appendingPathComponent("out")
        let work = dir.appendingPathComponent("work")
        try FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)

        var params = ConversionParameters()
        params.pageSelection = "2"
        let ctx = makeContext(input: input, workDir: work, outputDir: outDir,
                              type: .deletePages, parameters: params)

        let result = try await PageToolsEngine().convert(context: ctx)
        XCTAssertEqual(result.outputURLs.count, 1)
        let numbers = try encodedPageNumbers(of: result.outputURLs[0])
        XCTAssertEqual(numbers, [0, 2, 3, 4], "应只剩第 1、3、4、5 页")
    }

    /// 删除多页（区间写法）。
    func testDeletePagesRemovesRange() async throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let input = try makePDF(pageCount: 6, in: dir)
        let outDir = dir.appendingPathComponent("out")
        let work = dir.appendingPathComponent("work")
        try FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)

        var params = ConversionParameters()
        params.pageSelection = "2-3"
        let ctx = makeContext(input: input, workDir: work, outputDir: outDir,
                              type: .deletePages, parameters: params)

        let result = try await PageToolsEngine().convert(context: ctx)
        let numbers = try encodedPageNumbers(of: result.outputURLs[0])
        XCTAssertEqual(numbers, [0, 3, 4, 5])
    }

    /// 未指定页码时应报错，而不是静默产出原文件。
    func testDeletePagesWithoutSelectionThrows() async throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let input = try makePDF(pageCount: 3, in: dir)
        let outDir = dir.appendingPathComponent("out")
        let work = dir.appendingPathComponent("work")
        try FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)

        let ctx = makeContext(input: input, workDir: work, outputDir: outDir, type: .deletePages)
        do {
            _ = try await PageToolsEngine().convert(context: ctx)
            XCTFail("未指定页码时应当报错")
        } catch let error as ConversionError {
            guard case .invalidInput = error else {
                return XCTFail("应抛出 invalidInput，实际为 \(error)")
            }
        }
    }

    /// 页码超出文档范围时必须报错，而不是静默忽略。
    func testDeletePagesOutOfRangeThrows() async throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let input = try makePDF(pageCount: 3, in: dir)
        let outDir = dir.appendingPathComponent("out")
        let work = dir.appendingPathComponent("work")
        try FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)

        var params = ConversionParameters()
        params.pageSelection = "9"
        let ctx = makeContext(input: input, workDir: work, outputDir: outDir,
                              type: .deletePages, parameters: params)
        do {
            _ = try await PageToolsEngine().convert(context: ctx)
            XCTFail("越界页码应当报错")
        } catch let error as ConversionError {
            guard case .invalidInput = error else {
                return XCTFail("应抛出 invalidInput，实际为 \(error)")
            }
        }
    }

    /// 删光所有页时应报错，而不是产出空文件。
    func testDeleteAllPagesThrows() async throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let input = try makePDF(pageCount: 2, in: dir)
        let outDir = dir.appendingPathComponent("out")
        let work = dir.appendingPathComponent("work")
        try FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)

        var params = ConversionParameters()
        params.pageSelection = "1-2"
        let ctx = makeContext(input: input, workDir: work, outputDir: outDir,
                              type: .deletePages, parameters: params)
        do {
            _ = try await PageToolsEngine().convert(context: ctx)
            XCTFail("删除全部页面应当报错")
        } catch let error as ConversionError {
            guard case .invalidInput = error else {
                return XCTFail("应抛出 invalidInput，实际为 \(error)")
            }
        }
    }

    // MARK: - 提取页面

    /// 提取选中的页，原文档保持不变。
    func testExtractPagesProducesSelectedPagesOnly() async throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let input = try makePDF(pageCount: 5, in: dir)
        let outDir = dir.appendingPathComponent("out")
        let work = dir.appendingPathComponent("work")
        try FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)

        var params = ConversionParameters()
        params.pageSelection = "2,4"
        let ctx = makeContext(input: input, workDir: work, outputDir: outDir,
                              type: .extractPages, parameters: params)

        let result = try await PageToolsEngine().convert(context: ctx)
        let numbers = try encodedPageNumbers(of: result.outputURLs[0])
        XCTAssertEqual(numbers, [1, 3], "应只包含第 2、4 页，且保持文档顺序")

        // 原文件不应被修改
        let original = try encodedPageNumbers(of: input)
        XCTAssertEqual(original, [0, 1, 2, 3, 4])
    }

    /// 提取的产物文件名带 `_extracted` 后缀。
    func testExtractPagesOutputSuffix() {
        XCTAssertEqual(ConversionType.extractPages.outputSuffix, "_extracted")
    }

    // MARK: - 重排页面

    /// 重排按书写顺序生效：写 "5,1,3" 就得到 5 → 1 → 3。
    func testReorderPagesFollowsWrittenOrder() async throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let input = try makePDF(pageCount: 5, in: dir)
        let outDir = dir.appendingPathComponent("out")
        let work = dir.appendingPathComponent("work")
        try FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)

        var params = ConversionParameters()
        params.pageOrder = "5,1,3"
        let ctx = makeContext(input: input, workDir: work, outputDir: outDir,
                              type: .reorderPages, parameters: params)

        let result = try await PageToolsEngine().convert(context: ctx)
        let numbers = try encodedPageNumbers(of: result.outputURLs[0])
        XCTAssertEqual(numbers, [4, 0, 2, 1, 3],
                       "未点名的第 2、4 页应按原顺序补到末尾")
    }

    /// 只指定部分页时，其余页追加到末尾而不是被丢弃。
    func testReorderPagesKeepsRemainingPages() async throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let input = try makePDF(pageCount: 4, in: dir)
        let outDir = dir.appendingPathComponent("out")
        let work = dir.appendingPathComponent("work")
        try FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)

        var params = ConversionParameters()
        params.pageOrder = "3"
        let ctx = makeContext(input: input, workDir: work, outputDir: outDir,
                              type: .reorderPages, parameters: params)

        let result = try await PageToolsEngine().convert(context: ctx)
        let numbers = try encodedPageNumbers(of: result.outputURLs[0])
        XCTAssertEqual(numbers, [2, 0, 1, 3])
    }

    // MARK: - 注册表与产物命名

    /// 三个新类型都能在注册中心找到引擎。
    func testPageToolsTypesAreRegistered() {
        let registry = EngineRegistry.shared
        for type in [ConversionType.deletePages, .extractPages, .reorderPages] {
            XCTAssertNotNil(registry.engine(for: type), "\(type) 应当有对应引擎")
        }
    }

    /// 新类型属于「页面管理」分类，且在 MVP 中可用。
    func testNewTypesBelongToPageManageCategory() {
        for type in [ConversionType.deletePages, .extractPages, .reorderPages] {
            XCTAssertEqual(type.category, .pageManage)
            XCTAssertTrue(type.isAvailableInMVP)
        }
    }

    /// 产物后缀与 Web 版保持一致（语义后缀，非 rawValue）。
    func testOutputSuffixesAreSemantic() {
        XCTAssertEqual(ConversionType.deletePages.outputSuffix, "_pagesRemoved")
        XCTAssertEqual(ConversionType.extractPages.outputSuffix, "_extracted")
        XCTAssertEqual(ConversionType.reorderPages.outputSuffix, "_reordered")
    }
}
