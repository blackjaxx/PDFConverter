import Foundation

/// 转换操作的大分类维度，与 UI 侧边栏的分组一一对应。
///
/// 在 UI 中，用户首先看到的是这些分类（如"PDF → 图片"、"页面"、"安全"等），
/// 点击分类后再展开具体的 ``ConversionType``。新增类型时只需添加新的 case，
/// 并在 ``ConversionType.category`` 中建立映射关系即可。
///
/// 为什么需要两层枚举？
/// - ``ConversionCategory`` 负责 UI 分组，让用户按功能区域浏览
/// - ``ConversionType`` 负责具体的转换逻辑，引擎根据 type 决定调用哪个后端方法
/// - 这种设计使得 UI 层和引擎层解耦，UI 只需关心分类，引擎只需关心具体类型
public enum ConversionCategory: String, CaseIterable, Codable, Sendable {
    case pdfToImage
    case imageToPDF
    case pdfToText
    case officeToPDF
    case pdfToOffice
    case htmlToPDF
    case compress
    case merge
    case split
    case rotate
    case watermark
    case encrypt
    case decrypt
    case ocr
    case ai
    /// 页面管理（删除页 / 提取页 / 重排页）
    case pageManage
    /// 签名（可见签名）
    case sign

    /// 分类在 UI 中的显示名称，为所有分类提供统一的本地化文案入口。
    public var displayName: String {
        switch self {
        case .pdfToImage: return L10n.text("type.pdfToImage")
        case .imageToPDF: return L10n.text("type.imageToPDF")
        case .pdfToText: return L10n.text("type.pdfToText")
        case .officeToPDF: return L10n.text("type.officeToPDF")
        case .pdfToOffice: return L10n.text("type.pdfToOffice")
        case .htmlToPDF: return L10n.text("type.htmlToPDF")
        case .compress: return L10n.text("type.compress")
        case .merge: return L10n.text("type.pageOps")
        case .split: return L10n.text("type.pageOps")
        case .rotate: return L10n.text("type.edit")
        case .watermark: return L10n.text("type.edit")
        case .encrypt: return L10n.text("type.security")
        case .decrypt: return L10n.text("type.security")
        case .ocr: return L10n.text("type.ocr")
        case .ai: return L10n.text("type.ai")
        case .pageManage: return L10n.text("type.pageManage")
        case .sign: return L10n.text("type.sign")
        }
    }
}

/// 所有支持的转换类型枚举，每个 case 对应一个具体的转换操作。
///
/// 这是整个引擎系统的"菜单"——用户选择一种类型，系统根据类型查找
/// 对应的 ``ConversionEngine``，然后执行转换。
///
/// 设计要点：
/// - 实现 `Identifiable`，方便在 SwiftUI `List` 等视图中使用
/// - 实现 `Codable`，支持任务持久化和恢复
/// - 通过 `category` 属性映射到 ``ConversionCategory``，实现 UI 分组
/// - `isAvailableInMVP` 控制当前版本的功能可见性，未实现的功能设为 `false`
public enum ConversionType: String, CaseIterable, Codable, Identifiable, Sendable {
    case pdfToPNG
    case pdfToJPEG
    case pdfToTIFF
    case pngToPDF
    case jpegToPDF
    case pdfToText
    case wordToPDF
    case excelToPDF
    case pptToPDF
    case pdfToWord
    case pdfToExcel
    case htmlToPDF
    case compressPDF
    case mergePDF
    case splitPDF
    case rotatePDF
    case watermarkPDF
    case encryptPDF
    case decryptPDF
    case ocrSearchablePDF
    case pdfAISummary
    case pdfAITranslate
    case pdfAIToMarkdown
    case deletePages
    case extractPages
    case reorderPages
    case signPDF

    public var id: String { rawValue }

    /// 将该类型映射到其所属的 ``ConversionCategory``，是 UI 分组和过滤的依据。
    ///
    /// 例如 `.pdfToPNG`、`.pdfToJPEG`、`.pdfToTIFF` 都归入 `.pdfToImage` 分类，
    /// 在 UI 中表现为 "PDF → 图片" 分组下的三个选项。
    public var category: ConversionCategory {
        switch self {
        case .pdfToPNG, .pdfToJPEG, .pdfToTIFF: return .pdfToImage
        case .pngToPDF, .jpegToPDF: return .imageToPDF
        case .pdfToText: return .pdfToText
        case .wordToPDF, .excelToPDF, .pptToPDF: return .officeToPDF
        case .pdfToWord, .pdfToExcel: return .pdfToOffice
        case .htmlToPDF: return .htmlToPDF
        case .compressPDF: return .compress
        case .mergePDF: return .merge
        case .splitPDF: return .split
        case .rotatePDF: return .rotate
        case .watermarkPDF: return .watermark
        case .encryptPDF: return .encrypt
        case .decryptPDF: return .decrypt
        case .ocrSearchablePDF: return .ocr
        case .pdfAISummary, .pdfAITranslate, .pdfAIToMarkdown: return .ai
        case .deletePages, .extractPages, .reorderPages: return .pageManage
        case .signPDF: return .sign
        }
    }

    /// 类型在 UI 中的显示名称。
    public var displayName: String {
        switch self {
        case .pdfToPNG: return "PDF → PNG"
        case .pdfToJPEG: return "PDF → JPEG"
        case .pdfToTIFF: return "PDF → TIFF"
        case .pngToPDF: return "PNG → PDF"
        case .jpegToPDF: return "JPEG → PDF"
        case .pdfToText: return L10n.text("type.pdfToText")
        case .wordToPDF: return "Word → PDF"
        case .excelToPDF: return "Excel → PDF"
        case .pptToPDF: return "PPT → PDF"
        case .pdfToWord: return "PDF → Word"
        case .pdfToExcel: return "PDF → Excel"
        case .htmlToPDF: return "HTML → PDF"
        case .compressPDF: return L10n.text("type.compressPDF")
        case .mergePDF: return L10n.text("type.mergePDF")
        case .splitPDF: return L10n.text("type.splitPDF")
        case .rotatePDF: return L10n.text("type.rotatePDF")
        case .watermarkPDF: return L10n.text("type.watermarkPDF")
        case .encryptPDF: return L10n.text("type.encryptPDF")
        case .decryptPDF: return L10n.text("type.decryptPDF")
        case .ocrSearchablePDF: return L10n.text("type.ocrSearchablePDF")
        case .pdfAISummary: return L10n.text("type.pdfAISummary")
        case .pdfAITranslate: return L10n.text("type.pdfAITranslate")
        case .pdfAIToMarkdown: return L10n.text("type.pdfAIToMarkdown")
        case .deletePages: return L10n.text("type.deletePages")
        case .extractPages: return L10n.text("type.extractPages")
        case .reorderPages: return L10n.text("type.reorderPages")
        case .signPDF: return L10n.text("type.signPDF")
        }
    }

    /// 该类型是否需要网络连接。
    /// 目前只有 AI 相关功能（调用 DeepSeek API）需要网络，其他均为本地操作
    /// （`htmlToPDF` 虽然由 App 层的 WebKit 引擎处理，但渲染是纯本地的，不需要网络）。
    /// UI 层可根据这个属性显示网络依赖提示或离线模式警告。
    public var requiresNetwork: Bool {
        category == .ai
    }

    /// 该类型的引擎是否由 App 层注册（而非核心包 ``EngineRegistry`` 默认注册）。
    ///
    /// 核心包的默认引擎列表只包含不依赖 AppKit/WebKit 的引擎；
    /// `htmlToPDF`（AppWebKitEngine，依赖 WebKit）和 AI 三类（AppLLMEngine，依赖网络配置）
    /// 的引擎实现在 App 层，由 `AppViewModel.makeDefaultRegistry()` 注册。
    ///
    /// 单元测试用它区分「核心包必须提供引擎的本地类型」和「App 层提供引擎的类型」，
    /// 避免出现测试互相矛盾的断言。
    public var engineProvidedByAppLayer: Bool {
        switch self {
        case .htmlToPDF, .pdfAISummary, .pdfAITranslate, .pdfAIToMarkdown:
            return true
        default:
            return false
        }
    }

    /// 该类型在当前 MVP（最小可行产品）版本中是否可用。
    ///
    /// 用于控制功能的逐步发布——已实现并测试通过的类型设为 `true`，
    /// 尚未完成或需要后续版本支持的类型设为 `false`。
    /// UI 层根据这个属性决定是否显示该功能入口或将其置灰。
    ///
    /// 修复：`.pdfToWord` 和 `.pdfToExcel` 已实现（OfficeAutomationEngine +
    /// LibreOffice 回退），之前未加入列表是历史遗漏。现在补全，
    /// 否则这两个类型会被 SidebarView 标记为「预览」并禁用。
    ///
    /// 修复：`.pdfToTIFF`（PopplerEngine 一直支持）和 `.htmlToPDF`
    /// （AppWebKitEngine 已实现）同样补全，避免功能可用却显示「预览」徽章。
    public var isAvailableInMVP: Bool {
        switch self {
        case .pdfToPNG, .pdfToJPEG, .pdfToTIFF, .pngToPDF, .jpegToPDF, .mergePDF, .splitPDF, .rotatePDF,
             .pdfToText, .compressPDF, .wordToPDF, .excelToPDF, .pptToPDF, .ocrSearchablePDF,
             .pdfToWord, .pdfToExcel, .htmlToPDF,
             .pdfAISummary, .pdfAITranslate, .pdfAIToMarkdown,
             .deletePages, .extractPages, .reorderPages, .signPDF:
            return true
        default:
            return false
        }
    }

    /// 该类型接受的输入文件扩展名（小写，含点）。
    ///
    /// 与 Web 端 `web/app/catalog.py` 里每个类型的 `accept` 列表一一对应，
    /// 由 `Scripts/verify_type_accept.py` 校验两端一致。
    ///
    /// 这个列表有三个用途：
    /// - 桌面端的拖拽 / 文件选择时过滤掉不支持的文件
    /// - 链式处理时判断「这个产物能不能接着拿去转换」
    /// - UI 提示用户该类型支持哪些格式
    public var acceptedExtensions: [String] {
        switch self {
        case .pngToPDF:
            return [".png"]
        case .jpegToPDF:
            return [".jpg", ".jpeg"]
        case .wordToPDF:
            return [".docx", ".doc", ".rtf", ".odt", ".txt"]
        case .excelToPDF:
            return [".xlsx", ".xls", ".csv", ".ods"]
        case .pptToPDF:
            return [".pptx", ".ppt", ".odp"]
        case .htmlToPDF:
            return [".html", ".htm"]
        case .pdfToPNG, .pdfToJPEG, .pdfToTIFF, .pdfToText, .pdfToWord, .pdfToExcel,
             .compressPDF, .mergePDF, .splitPDF, .rotatePDF, .watermarkPDF,
             .encryptPDF, .decryptPDF, .ocrSearchablePDF,
             .pdfAISummary, .pdfAITranslate, .pdfAIToMarkdown,
             .deletePages, .extractPages, .reorderPages, .signPDF:
            return [".pdf"]
        }
    }

    /// 判断某个文件能否作为该类型的输入。
    ///
    /// - Parameter url: 输入文件 URL
    /// - Returns: 扩展名在允许列表内时返回 true
    public func accepts(_ url: URL) -> Bool {
        acceptedExtensions.contains(url.pathExtension.lowercased())
    }

    /// 产物文件名后缀（跨端共用的唯一命名来源）。
    ///
    /// v0.6.1 修复：此前桌面版 `PDFKitEngine` 用 `_\(rawValue)` 做后缀
    /// （产出 `报告_rotatePDF.pdf`、`报告_mergePDF.pdf`），Web 版用语义名
    /// （`报告_rotated.pdf`、`报告_merged.pdf`）——同一份文件在两端转出
    /// 不同名字，破坏了「转换引擎与桌面版一一对应」的承诺。
    ///
    /// 现在把命名规则收敛到这里，桌面版与 Web 版共用同一份定义：
    /// - Web 版对应实现在 `web/app/catalog.py` 的 `OUTPUT_SUFFIX`，
    ///   两处必须保持同步（`Scripts/verify_output_suffix.py` 会校验）
    /// - 命名沿用各平台已有的语义后缀风格（`_compressed` / `_rotated` /
    ///   `_watermarked` / `_encrypted` …），与现有产物名保持兼容
    ///
    /// 约定：
    /// - PDF → 图片由 Poppler 引擎按 `原名-页码.扩展名` 命名，无需后缀
    /// - Office → PDF 输出与源文件同名但扩展名不同（`报告.docx` → `报告.pdf`），
    ///   这是转换器的通用惯例，也与 Web 版既有行为一致
    public var outputSuffix: String {
        switch self {
        case .pdfToPNG, .pdfToJPEG, .pdfToTIFF: return ""
        case .pngToPDF, .jpegToPDF: return "_merged"
        case .pdfToText: return "_text"
        case .wordToPDF, .excelToPDF, .pptToPDF: return ""
        case .pdfToWord, .pdfToExcel: return ""
        case .htmlToPDF: return ""
        case .compressPDF: return "_compressed"
        case .mergePDF: return "_merged"
        case .splitPDF: return "_split"
        case .rotatePDF: return "_rotated"
        case .watermarkPDF: return "_watermarked"
        case .encryptPDF: return "_encrypted"
        case .decryptPDF: return "_decrypted"
        case .ocrSearchablePDF: return "_ocr"
        case .pdfAISummary: return "_summary"
        case .pdfAITranslate: return "_translated"
        case .pdfAIToMarkdown: return "_md"
        case .deletePages: return "_pagesRemoved"
        case .extractPages: return "_extracted"
        case .reorderPages: return "_reordered"
        case .signPDF: return "_signed"
        }
    }
}
