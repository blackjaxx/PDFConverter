import Foundation
import PDFKit
import AppKit

/// 可见签名引擎 —— 在 PDF 指定页的指定位置写入签名图片或签名文字。
///
/// ## 这是什么，不是什么
///
/// - **是**：可见签名。签名图片或签名文字被写到页面上，签名人 / 日期
///   写进 PDF 元数据（`/Author`、`/Keywords`）。
/// - **不是**：PKCS#7 数字证书签名。那需要证书导入、密钥管理、时间戳服务与
///   合规验证，是另一个量级的工程。与其做一个半吊子的，不如在文档里
///   把「可见签名，非数字证书签名」写清楚。
///
/// ## 两条写入路径（各有取舍）
///
/// - **文字签名**：用 ``PDFAnnotation`` 的 `.freeText` 注解写入。
///   原文档结构完全保留（书签、表单域、交互元素都不受影响），是最优路径。
/// - **图片签名**：`PDFAnnotation` **没有图片属性**（PDFKit 公开 API 里
///   `PDFAnnotation` 只有 `contents` / `font` / `fontColor` / `color` / `alignment`
///   等文本相关属性），因此只能走「用 `CGContext` 重绘整份文档」的路径：
///   页面内容以矢量方式重绘，签名图片叠在目标页上。
///   代价是**书签、表单域、交互元素不随重绘保留**，
///   因此两种模式的保真度并不相同，界面与文档都做了区分说明。
///
/// ## 坐标系
///
/// PDFKit 的 y 轴**向上**（原点在左下角），而 Web 端 PyMuPDF 的 y 轴**向下**
/// （原点在左上角）。同一份代码在两端会得到上下颠倒的结果，
/// 因此这里按**视觉位置**换算：位置标识（`br` / `bl` / `tr` / `tl`）
/// 在两端都表示同一个角。
public struct SignatureEngine: ConversionEngine {
    public init() {}
    public let kind: EngineKind = .pdfKit

    public func supportedTypes() -> Set<ConversionType> {
        [.signPDF]
    }

    public func convert(context: ConversionContext) async throws -> ConversionResult {
        guard let input = context.job.inputURLs.first else {
            throw ConversionError.invalidInput("请选择 PDF 文件")
        }
        guard let doc = PDFDocument(url: input) else {
            throw ConversionError.invalidInput("无法打开 PDF")
        }

        let params = context.job.parameters
        let pageIndex = params.signPage > 0 ? params.signPage - 1 : doc.pageCount - 1
        guard pageIndex >= 0, pageIndex < doc.pageCount else {
            throw ConversionError.invalidInput("页码超出文档范围（共 \(doc.pageCount) 页）")
        }
        guard let page = doc.page(at: pageIndex) else {
            throw ConversionError.invalidInput("无法打开目标页")
        }

        let bounds = page.bounds(for: .mediaBox)
        let isImageMode = params.signMode == "image"

        // 先写临时文件，成功后再原子替换到最终位置
        let finalOut = try context.makeOutputURL(suffix: context.job.type.outputSuffix, extension: "pdf")
        let out = try context.makeTempOutputURL(suffix: context.job.type.outputSuffix, extension: "pdf")

        if isImageMode {
            guard let data = params.signImage, !data.isEmpty else {
                throw ConversionError.invalidInput("请选择签名图片")
            }
            guard let image = NSImage(data: data) else {
                throw ConversionError.invalidInput("无法读取签名图片")
            }
            let rect = Self.signatureRect(bounds: bounds, position: params.signPosition,
                                          width: 120, height: 45)
            // 只重绘**目标页**，再把这页替换回原文档：
            // 其余页面的内容与文档结构（书签、表单域、交互元素）原封不动。
            let rendered = try renderPage(page, overlay: image, rect: rect,
                                         in: context.workDirectory)
            guard let single = PDFDocument(url: rendered),
                  let newPage = single.page(at: 0)?.copy() as? PDFPage else {
                throw ConversionError.outputMissing(rendered.path)
            }
            doc.removePage(at: pageIndex)
            doc.insert(newPage, at: pageIndex)

            var attributes = doc.documentAttributes ?? [:]
            if let signer = params.signerName, !signer.isEmpty {
                // 用 PDF 标准的字符串键，而不是 PDFDocumentAttribute 常量：
                // 后者是 CFString，作为 AnyHashable 键与 PDFKit 实际存储的
                // AnyHashable("Author") 不相等，写进去读不出来。
                attributes["Author"] = signer
            }
            if let date = params.signDate, !date.isEmpty {
                attributes["Keywords"] = "signed:\(date)"
            }
            doc.documentAttributes = attributes

            guard doc.write(to: out) else {
                throw ConversionError.outputMissing(out.path)
            }
        } else {
            guard let text = params.signText, !text.trimmingCharacters(in: .whitespaces).isEmpty else {
                throw ConversionError.invalidInput("请输入签名文字")
            }
            guard let signer = params.signerName, !signer.trimmingCharacters(in: .whitespaces).isEmpty else {
                throw ConversionError.invalidInput("请填写签名人姓名")
            }
            let rect = Self.signatureRect(bounds: bounds, position: params.signPosition,
                                          width: 160, height: 40)
            let annotation = PDFAnnotation(bounds: rect, forType: .freeText, withProperties: nil)
            annotation.contents = text
            annotation.font = NSFont.systemFont(ofSize: 20)
            annotation.fontColor = NSColor.black
            annotation.color = NSColor.clear
            annotation.alignment = NSTextAlignment.center
            page.addAnnotation(annotation)

            var attributes = doc.documentAttributes ?? [:]
            if let signer = params.signerName, !signer.isEmpty {
                // 用 PDF 标准的字符串键，而不是 PDFDocumentAttribute 常量：
                // 后者是 CFString，作为 AnyHashable 键与 PDFKit 实际存储的
                // AnyHashable("Author") 不相等，写进去读不出来。
                attributes["Author"] = signer
            }
            if let date = params.signDate, !date.isEmpty {
                attributes["Keywords"] = "signed:\(date)"
            }
            doc.documentAttributes = attributes

            guard doc.write(to: out) else {
                throw ConversionError.outputMissing(out.path)
            }
        }

        try context.commitOutput(out, to: finalOut)
        return ConversionResult(outputURLs: [finalOut])
    }

    /// 用 `CGContext` 渲染**单页**，并把签名图片叠上去。
    ///
    /// 页面内容以**矢量**方式重绘（`PDFPage.draw(with:to:)`），
    /// 因此文字仍是文字、图形仍是图形，产物依然可搜索、不会糊成位图。
    ///
    /// 只渲染一页、而不是整份文档，是为了保住其余页面的文档结构：
    /// 调用方会把这一页替换回原文档，因此书签、表单域、交互元素
    /// 都在**未被签名的那些页**上完整保留。
    private func renderPage(
        _ page: PDFPage,
        overlay image: NSImage,
        rect: CGRect,
        in workDirectory: URL
    ) throws -> URL {
        let box = page.bounds(for: .mediaBox)
        var mediaBox = box
        let url = workDirectory.appendingPathComponent("signature_page_\(UUID().uuidString).pdf")
        guard let consumer = CGDataConsumer(url: url as CFURL),
              let ctx = CGContext(consumer: consumer, mediaBox: &mediaBox, nil) else {
            throw ConversionError.outputMissing(url.path)
        }
        // beginPDFPage(nil) 表示沿用创建 context 时的 mediaBox（即本页尺寸）
        ctx.beginPDFPage(nil)
        ctx.translateBy(x: -box.origin.x, y: -box.origin.y)
        page.draw(with: .mediaBox, to: ctx)
        if let cgImage = image.cgImage(forProposedRect: nil, context: nil, hints: nil) {
            ctx.draw(cgImage, in: rect)
        }
        ctx.endPDFPage()
        ctx.closePDF()
        return url
    }

    /// 按视觉位置计算签名矩形。
    ///
    /// - Parameters:
    ///   - bounds: 页面尺寸（mediaBox）
    ///   - position: `br` / `bl` / `tr` / `tl`
    ///   - width: 签名宽度
    ///   - height: 签名高度
    /// - Returns: 页面坐标系（左下角原点）中的签名矩形
    static func signatureRect(bounds: CGRect, position: String, width: CGFloat, height: CGFloat) -> CGRect {
        let marginX = bounds.width * 0.06
        let marginY = bounds.height * 0.06
        let x = (position == "br" || position == "tr")
            ? bounds.width - marginX - width
            : marginX
        // PDFKit 的 y 轴向上：较小的 y 靠底部，因此「底部」用 marginY
        let y = (position == "bl" || position == "br")
            ? marginY
            : bounds.height - marginY - height
        return CGRect(x: x, y: y, width: width, height: height)
    }
}
