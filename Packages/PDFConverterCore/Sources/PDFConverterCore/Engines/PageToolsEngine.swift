import Foundation
import PDFKit

/// 页面管理引擎 —— 删除页 / 提取页 / 重排页。
///
/// 这三个操作补齐了 PDF 工具的「页面组织」能力。此前项目只能整体合并与整体拆分，
/// 用户拿到一份 200 页 PDF 想抽出第 3、17、88 页，只能去别的工具——这是使用频次
/// 最高的一类操作，缺了它，项目就只是个格式转换器。
///
/// ## 为什么用独立引擎而不是塞进 ``PDFKitEngine``
///
/// 项目把「可插拔引擎」当作核心设计卖点：新增一种转换能力 = 实现一个
/// ``ConversionEngine`` 并注册，**不改动任何现有代码**。把页面管理单列成一个引擎，
/// 既保持了 ``PDFKitEngine`` 专注于「渲染与组装」，也让设置页能按引擎维度
/// 清晰展示各后端的能力分布。
///
/// ## 为什么不用 CLI 工具
///
/// - 删除 / 提取 / 重排都是纯页面级操作，PDFKit 的 `PDFDocument` 一步到位
/// - 不引入额外依赖（qpdf 能做提取，但要自己拼命令且无法表达任意顺序）
/// - 桌面版与 Web 端都能用各自平台的原生 PDF 库实现同一套语义
///
/// 引擎种类复用 ``EngineKind/pdfKit``：它们确实都基于 macOS 的 PDFKit，
/// 且不依赖任何外部 CLI 工具，设置页的工具可用性报告无需变动。
public struct PageToolsEngine: ConversionEngine {
    public init() {}
    public let kind: EngineKind = .pdfKit

    public func supportedTypes() -> Set<ConversionType> {
        [.deletePages, .extractPages, .reorderPages]
    }

    public func convert(context: ConversionContext) async throws -> ConversionResult {
        switch context.job.type {
        case .deletePages:
            return try await deletePages(context: context)
        case .extractPages:
            return try await extractPages(context: context)
        case .reorderPages:
            return try await reorderPages(context: context)
        default:
            throw ConversionError.unsupportedType(context.job.type)
        }
    }

    // MARK: - 删除页面

    /// 删除指定页码，输出剩余页组成的新 PDF。
    ///
    /// 实现要点：页码从 1 开始（用户视角），而 `PDFDocument` 的索引从 0 开始，
    /// 因此要先减 1。删除时**从后往前删**——前面的删除会让后面的索引整体前移，
    /// 从前往后删会导致漏删。
    ///
    /// - Note: 删除后不允许页面数为 0，全部页都被删掉时抛出错误
    private func deletePages(context: ConversionContext) async throws -> ConversionResult {
        guard let input = context.job.inputURLs.first else {
            throw ConversionError.invalidInput("请选择 PDF 文件")
        }
        guard let doc = PDFDocument(url: input) else {
            throw ConversionError.invalidInput("无法打开 PDF")
        }

        let selection = try resolveSelection(
            context.job.parameters.pageSelection,
            pageCount: doc.pageCount,
            allowEmpty: false
        )
        // 升序去重后反向删除，避免索引前移导致漏删
        for index in selection.sorted(by: >) {
            doc.removePage(at: index - 1)
        }

        guard doc.pageCount > 0 else {
            throw ConversionError.invalidInput("所有页面都被删除，无法生成结果")
        }

        return try await write(doc: doc, context: context)
    }

    // MARK: - 提取页面

    /// 把指定页码抽取成一份新的 PDF，原文件保持不变。
    ///
    /// 与删除的区别：删除是「从原文档中去掉」，提取是「挑出来另存一份」，
    /// 后者不动原文件的任何一页。
    private func extractPages(context: ConversionContext) async throws -> ConversionResult {
        guard let input = context.job.inputURLs.first else {
            throw ConversionError.invalidInput("请选择 PDF 文件")
        }
        guard let doc = PDFDocument(url: input) else {
            throw ConversionError.invalidInput("无法打开 PDF")
        }

        let selection = try resolveSelection(
            context.job.parameters.pageSelection,
            pageCount: doc.pageCount,
            allowEmpty: false
        )

        let extracted = PDFDocument()
        var inserted = 0
        // 按文档顺序插入，保证产物里的页序与原文件一致
        for pageNumber in selection.sorted() {
            guard let page = doc.page(at: pageNumber - 1)?.copy() as? PDFPage else { continue }
            extracted.insert(page, at: inserted)
            inserted += 1
        }

        guard inserted > 0 else {
            throw ConversionError.invalidInput("没有可提取的页面")
        }

        return try await write(doc: extracted, context: context)
    }

    // MARK: - 重排页面

    /// 按用户指定的顺序重新排列页面。
    ///
    /// 语义与删除 / 提取不同：**顺序本身就是内容**。
    /// 用户写 `"5,1,3"`，产物就是第 5 页 → 第 1 页 → 第 3 页，
    /// 因此这里刻意使用 ``PageSelectionParser/parse(_:)``（保持书写顺序）
    /// 而非 `parseSorted(_:)`。
    ///
    /// 未在表达式中出现的页面会被**追加到末尾**，并保持原相对顺序——
    /// 这样用户只想把前几页调换位置时，不必把整份文档的页码都写出来。
    private func reorderPages(context: ConversionContext) async throws -> ConversionResult {
        guard let input = context.job.inputURLs.first else {
            throw ConversionError.invalidInput("请选择 PDF 文件")
        }
        guard let doc = PDFDocument(url: input) else {
            throw ConversionError.invalidInput("无法打开 PDF")
        }

        let ordered = try resolveSelection(
            context.job.parameters.pageOrder,
            pageCount: doc.pageCount,
            allowEmpty: false
        )

        // 未被点名的页面按原顺序补到末尾
        let listed = Set(ordered)
        let remaining = (1...doc.pageCount).filter { !listed.contains($0) }
        let finalOrder = ordered + remaining

        let reordered = PDFDocument()
        var inserted = 0
        for pageNumber in finalOrder {
            guard let page = doc.page(at: pageNumber - 1)?.copy() as? PDFPage else { continue }
            reordered.insert(page, at: inserted)
            inserted += 1
        }

        guard inserted > 0 else {
            throw ConversionError.invalidInput("没有可重排的页面")
        }

        return try await write(doc: reordered, context: context)
    }

    // MARK: - 公共辅助

    /// 解析并校验页码表达式。
    ///
    /// - Parameters:
    ///   - spec: 页码表达式（如 `"1-3,5"`），为空表示未指定
    ///   - pageCount: 文档总页数，用于越界校验
    ///   - allowEmpty: 是否允许空选择（false 时未指定即报错）
    /// - Returns: 去重后的页码数组，保持书写顺序
    private func resolveSelection(_ spec: String?, pageCount: Int, allowEmpty: Bool) throws -> [Int] {
        let pages = PageSelectionParser.parse(spec)
        if pages.isEmpty {
            if allowEmpty { return [] }
            throw ConversionError.invalidInput("请填写页码，例如 1-3,5")
        }
        if let outOfRange = pages.first(where: { $0 > pageCount }) {
            throw ConversionError.invalidInput("页码 \(outOfRange) 超出文档范围（共 \(pageCount) 页）")
        }
        return pages
    }

    /// 把文档写到临时文件，再原子替换到最终位置。
    ///
    /// 与其他引擎保持一致：**先写临时文件、成功后再替换目标**，
    /// 转换失败时用户原有的产物不会被破坏。
    private func write(doc: PDFDocument, context: ConversionContext) async throws -> ConversionResult {
        let finalOut = try context.makeOutputURL(suffix: context.job.type.outputSuffix, extension: "pdf")
        let out = try context.makeTempOutputURL(suffix: context.job.type.outputSuffix, extension: "pdf")
        guard doc.write(to: out) else {
            throw ConversionError.outputMissing(out.path)
        }
        try context.commitOutput(out, to: finalOut)
        return ConversionResult(outputURLs: [finalOut])
    }
}
