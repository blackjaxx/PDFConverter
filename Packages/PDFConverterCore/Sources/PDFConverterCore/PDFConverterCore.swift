/// PDFConverterCore 是整个 PDF 转换引擎的核心 Package。
///
/// 它提供了一套可插拔的转换引擎架构，支持 PDF 与图片、Office 文档、
/// 文本等多种格式之间的互转，以及合并、拆分、加密、OCR、AI 摘要等高级功能。
///
/// 设计理念：
/// - 所有转换操作通过统一的 ``ConversionEngine`` 协议接入，新增引擎无需修改核心逻辑。
/// - 任务调度由 ``JobOrchestrator`` 管理，使用 Swift Actor 保证线程安全。
/// - CLI 工具（Poppler、qpdf、Ghostscript 等）通过 ``ToolLocator`` 统一查找，
///   优先使用 App 内捆绑的版本，回退到系统 PATH 中的版本。
///
/// ## 关于类型名
///
/// v0.6.3：这个枚举原先叫 `PDFConverterCore`，与**模块名完全相同**。
/// Swift 里模块名会被同名类型遮蔽，导致 App 层写
/// `PDFConverterCore.AppLogger` 时被解析成
/// 「枚举 `PDFConverterCore` 的成员类型 `AppLogger`」而编译失败——
/// 实际上 Core 里根本没有这样的嵌套类型。
///
/// 改名为 ``CoreInfo`` 消除歧义。版本号因此通过
/// `PDFConverterCore.CoreInfo.version` 访问。
public enum CoreInfo {
    /// Package 的语义化版本号，遵循 `主版本.次版本.修订号` 格式。
    ///
    /// 注意：App 界面的「版本」一栏读的是 `Bundle.main` 里的
    /// `CFBundleShortVersionString`（由 pbxproj 的 `MARKETING_VERSION` 注入），
    /// 那才是对用户可见的真值。这里的常量供 package 内部与测试使用，
    /// 发布时需与 `MARKETING_VERSION` 保持一致——
    /// `Scripts/verify_version.py` 会在 CI 里检查两者是否漂移。
    public static let version = "0.6.0"
}
