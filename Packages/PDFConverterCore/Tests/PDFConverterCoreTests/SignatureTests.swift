import XCTest
import PDFKit
import AppKit
@testable import PDFConverterCore

/// 可见签名的测试（Swift 端）。
///
/// 与 Web 端 `web/tests/test_sign.py` 锁定同一套语义。
/// 特别关注**坐标系**：PDFKit 的 y 轴向上，Web 端 PyMuPDF 的 y 轴向下，
/// 同一个位置标识在两端必须落在同一个视觉角上。
final class SignatureTests: XCTestCase {

    // MARK: - 测试夹具

    private func makePDF(pageCount: Int, in dir: URL, name: String = "input.pdf") throws -> URL {
        let doc = PDFDocument()
        for i in 0..<pageCount {
            let ctx = CGContext(
                data: nil, width: 300, height: 200,
                bitsPerComponent: 8, bytesPerRow: 0,
                space: CGColorSpaceCreateDeviceRGB(),
                bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
            )!
            ctx.setFillColor(CGColor(gray: 1, alpha: 1))
            ctx.fill(CGRect(x: 0, y: 0, width: 300, height: 200))
            let cgImage = ctx.makeImage()!
            let image = NSImage(cgImage: cgImage, size: NSSize(width: 300, height: 200))
            guard let page = PDFPage(image: image) else { throw XCTSkip("无法创建测试页") }
            doc.insert(page, at: i)
        }
        let url = dir.appendingPathComponent(name)
        XCTAssertTrue(doc.write(to: url))
        return url
    }

    /// 造一张小图当签名图片。
    private func makeSignatureImage() -> Data {
        let ctx = CGContext(
            data: nil, width: 40, height: 20,
            bitsPerComponent: 8, bytesPerRow: 0,
            space: CGColorSpaceCreateDeviceRGB(),
            bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
        )!
        ctx.setFillColor(CGColor(red: 0, green: 0, blue: 1, alpha: 1))
        ctx.fill(CGRect(x: 0, y: 0, width: 40, height: 20))
        let rep = NSBitmapImageRep(cgImage: ctx.makeImage()!)
        return rep.representation(using: .png, properties: [:])!
    }

    private func makeContext(
        input: URL, workDir: URL, outputDir: URL,
        parameters: ConversionParameters
    ) -> ConversionContext {
        let job = ConversionJob(type: .signPDF, inputURLs: [input],
                                outputDirectory: outputDir, parameters: parameters)
        return ConversionContext(job: job, workDirectory: workDir, toolsRoot: nil)
    }

    private func makeTempDir() throws -> URL {
        let dir = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_sign_\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        return dir
    }

    // MARK: - 位置换算

    /// PDFKit 的 y 轴向上：右下角的 y 应该接近 0（页面底部）。
    func testBottomRightPosition() {
        let bounds = CGRect(x: 0, y: 0, width: 300, height: 200)
        let rect = SignatureEngine.signatureRect(bounds: bounds, position: "br",
                                                 width: 100, height: 40)
        XCTAssertGreaterThan(rect.minX, 150, "右下角应靠右")
        XCTAssertLessThan(rect.minY, 50, "PDFKit 中底部是较小的 y")
        XCTAssertLessThanOrEqual(rect.maxY, bounds.height)
    }

    /// 左上角：x 靠左，y 接近页面顶部。
    func testTopLeftPosition() {
        let bounds = CGRect(x: 0, y: 0, width: 300, height: 200)
        let rect = SignatureEngine.signatureRect(bounds: bounds, position: "tl",
                                                 width: 100, height: 40)
        XCTAssertLessThan(rect.minX, 50)
        XCTAssertGreaterThan(rect.minY, 120, "PDFKit 中顶部是较大的 y")
    }

    /// 四个位置互不重合。
    func testFourPositionsAreDistinct() {
        let bounds = CGRect(x: 0, y: 0, width: 300, height: 200)
        let rects = ["br", "bl", "tr", "tl"].map {
            SignatureEngine.signatureRect(bounds: bounds, position: $0, width: 100, height: 40)
        }
        for i in 0..<rects.count {
            for j in (i + 1)..<rects.count {
                XCTAssertFalse(rects[i].equalTo(rects[j]), "位置 \(i) 与 \(j) 不应重合")
            }
        }
    }

    // MARK: - 行为

    /// 渲染 PDF 指定坐标点的像素颜色（用于验证签名图片确实画上去了）。
    private func pixelColor(at point: CGPoint, of pdf: URL, pageIndex: Int) -> (UInt8, UInt8, UInt8)? {
        guard let doc = CGPDFDocument(pdf as CFURL),
              let page = doc.page(at: pageIndex + 1) else { return nil }
        let box = page.getBoxRect(.mediaBox)
        let scale: CGFloat = 2
        let width = Int(box.width * scale), height = Int(box.height * scale)
        guard let ctx = CGContext(
            data: nil, width: width, height: height,
            bitsPerComponent: 8, bytesPerRow: 0,
            space: CGColorSpaceCreateDeviceRGB(),
            bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
        ) else { return nil }
        ctx.setFillColor(CGColor(gray: 1, alpha: 1))
        ctx.fill(CGRect(x: 0, y: 0, width: width, height: height))
        ctx.scaleBy(x: scale, y: scale)
        ctx.translateBy(x: -box.origin.x, y: -box.origin.y)
        ctx.drawPDFPage(page)
        guard let image = ctx.makeImage(),
              let data = image.dataProvider?.data,
              let ptr = CFDataGetBytePtr(data) else { return nil }
        let x = Int(point.x * scale)
        // CGPDF 坐标系 y 轴向上，而位图数据的行序是从上到下，
        // 因此取样行号需要翻转，否则会取到页面另一侧的颜色。
        let y = height - 1 - Int(point.y * scale)
        let offset = y * image.bytesPerRow + x * 4
        return (ptr[offset], ptr[offset + 1], ptr[offset + 2])
    }

    /// 图片签名：签名图片应真的画到目标页上（渲染该点应为签名图的蓝色）。
    ///
    /// 图片签名走的是「CGContext 重绘」路径——`PDFAnnotation` 没有图片属性，
    /// 无法像文字签名那样直接加注解，因此用渲染取色来验证。
    func testImageSignatureDrawsImageOnTargetPage() async throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let input = try makePDF(pageCount: 1, in: dir)
        let outDir = dir.appendingPathComponent("out")
        let work = dir.appendingPathComponent("work")
        try FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)

        var params = ConversionParameters()
        params.signMode = "image"
        params.signImage = makeSignatureImage()
        params.signerName = "李四"
        let ctx = makeContext(input: input, workDir: work, outputDir: outDir, parameters: params)

        let result = try await SignatureEngine().convert(context: ctx)
        let doc = PDFDocument(url: result.outputURLs[0])
        XCTAssertNotNil(doc)
        XCTAssertEqual(doc!.pageCount, 1, "重绘后页数应保持不变")

        // 签名图片是纯蓝色 (0,0,255)，画在右下角；取该处像素验证
        let bounds = CGRect(x: 0, y: 0, width: 300, height: 200)
        let rect = SignatureEngine.signatureRect(bounds: bounds, position: "br",
                                                 width: 120, height: 45)
        let center = CGPoint(x: rect.midX, y: rect.midY)
        let color = pixelColor(at: center, of: result.outputURLs[0], pageIndex: 0)
        XCTAssertNotNil(color)
        XCTAssertLessThan(Int(color!.0), 90, "签名中心应为蓝色（红通道接近 0）")
        XCTAssertGreaterThan(Int(color!.2), 180, "签名中心应为蓝色（蓝通道很高）")

        let author = doc!.documentAttributes?["Author"] as? String
        XCTAssertEqual(author, "李四")
    }

    /// 文字签名：产出页面里应有一个 freeText 注解。
    func testTextSignatureAddsFreeTextAnnotation() async throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let input = try makePDF(pageCount: 1, in: dir)
        let outDir = dir.appendingPathComponent("out")
        let work = dir.appendingPathComponent("work")
        try FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)

        var params = ConversionParameters()
        params.signMode = "text"
        params.signText = "张三"
        params.signerName = "张三"
        params.signDate = "2026-12-19"
        let ctx = makeContext(input: input, workDir: work, outputDir: outDir, parameters: params)

        let result = try await SignatureEngine().convert(context: ctx)
        let doc = PDFDocument(url: result.outputURLs[0])
        XCTAssertNotNil(doc)
        // 注意：PDFAnnotationSubtype.freeText.rawValue 是 "/FreeText"（带前导斜杠），
        // 而 PDFAnnotation.type 返回的是 "FreeText"，不能直接相等比较。
        let texts = doc!.page(at: 0)!.annotations.filter {
            $0.type?.hasSuffix("FreeText") == true
        }
        XCTAssertEqual(texts.count, 1)
        XCTAssertEqual(texts.first?.contents, "张三")
        // PDFKit 会把 Keywords 存成单元素数组，这里两种形态都接受
        let rawKeywords = doc!.documentAttributes?["Keywords"]
        let keywords = (rawKeywords as? [String])?.first ?? (rawKeywords as? String)
        XCTAssertEqual(keywords, "signed:2026-12-19")
    }

    /// signPage 为 0 时默认签在最后一页。
    func testDefaultSignsOnLastPage() async throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let input = try makePDF(pageCount: 3, in: dir)
        let outDir = dir.appendingPathComponent("out")
        let work = dir.appendingPathComponent("work")
        try FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)

        var params = ConversionParameters()
        params.signMode = "text"
        params.signText = "签名"
        params.signerName = "王五"
        params.signPage = 0
        let ctx = makeContext(input: input, workDir: work, outputDir: outDir, parameters: params)

        let result = try await SignatureEngine().convert(context: ctx)
        let doc = PDFDocument(url: result.outputURLs[0])!
        XCTAssertEqual(doc.page(at: 2)!.annotations.count, 1, "应签在最后一页")
        XCTAssertEqual(doc.page(at: 0)!.annotations.count, 0)
    }

    /// 图片模式缺少图片时应报错。
    func testImageModeWithoutImageThrows() async throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let input = try makePDF(pageCount: 1, in: dir)
        let outDir = dir.appendingPathComponent("out")
        let work = dir.appendingPathComponent("work")
        try FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)

        var params = ConversionParameters()
        params.signMode = "image"
        params.signImage = nil
        let ctx = makeContext(input: input, workDir: work, outputDir: outDir, parameters: params)

        do {
            _ = try await SignatureEngine().convert(context: ctx)
            XCTFail("缺少签名图片时应当报错")
        } catch let error as ConversionError {
            guard case .invalidInput = error else {
                return XCTFail("应抛出 invalidInput，实际为 \(error)")
            }
        }
    }

    /// 文字模式缺少签名文字时应报错。
    func testTextModeWithoutTextThrows() async throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let input = try makePDF(pageCount: 1, in: dir)
        let outDir = dir.appendingPathComponent("out")
        let work = dir.appendingPathComponent("work")
        try FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)

        var params = ConversionParameters()
        params.signMode = "text"
        params.signText = nil
        params.signerName = "赵六"
        let ctx = makeContext(input: input, workDir: work, outputDir: outDir, parameters: params)

        do {
            _ = try await SignatureEngine().convert(context: ctx)
            XCTFail("缺少签名文字时应当报错")
        } catch let error as ConversionError {
            guard case .invalidInput = error else {
                return XCTFail("应抛出 invalidInput，实际为 \(error)")
            }
        }
    }

    /// 页码越界应报错。
    func testPageOutOfRangeThrows() async throws {
        let dir = try makeTempDir()
        defer { try? FileManager.default.removeItem(at: dir) }
        let input = try makePDF(pageCount: 2, in: dir)
        let outDir = dir.appendingPathComponent("out")
        let work = dir.appendingPathComponent("work")
        try FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)

        var params = ConversionParameters()
        params.signMode = "text"
        params.signText = "签名"
        params.signerName = "孙七"
        params.signPage = 9
        let ctx = makeContext(input: input, workDir: work, outputDir: outDir, parameters: params)

        do {
            _ = try await SignatureEngine().convert(context: ctx)
            XCTFail("越界页码应当报错")
        } catch let error as ConversionError {
            guard case .invalidInput = error else {
                return XCTFail("应抛出 invalidInput，实际为 \(error)")
            }
        }
    }

    // MARK: - 目录

    func testSignTypeIsRegistered() {
        XCTAssertNotNil(EngineRegistry.shared.engine(for: .signPDF))
    }

    func testSignTypeBelongsToSecurityCategory() {
        XCTAssertEqual(ConversionType.signPDF.category, .sign)
        XCTAssertTrue(ConversionType.signPDF.isAvailableInMVP)
        XCTAssertEqual(ConversionType.signPDF.outputSuffix, "_signed")
    }
}
