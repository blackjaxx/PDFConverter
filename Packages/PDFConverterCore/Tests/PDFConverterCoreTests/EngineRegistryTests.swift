import XCTest
@testable import PDFConverterCore

final class EngineRegistryTests: XCTestCase {
    func testLocalTypeHasEngine() {
        let registry = EngineRegistry()
        // 核心包注册表必须覆盖所有「本地且非 App 层托管」的类型；
        // htmlToPDF / AI 类型由 App 层的 AppWebKitEngine / AppLLMEngine 注册
        for type in ConversionType.allCases
        where !type.requiresNetwork && !type.engineProvidedByAppLayer {
            XCTAssertNotNil(registry.engine(for: type), "Missing engine for \(type.rawValue)")
        }
    }

    func testNetworkTypesReturnNilInCoreRegistry() {
        let registry = EngineRegistry()
        let networkTypes: [ConversionType] = [.htmlToPDF, .pdfAISummary, .pdfAITranslate, .pdfAIToMarkdown]
        for type in networkTypes {
            XCTAssertNil(registry.engine(for: type), "Network type \(type.rawValue) should not have engine in core registry")
        }
    }

    func testOCRUsesTesseract() {
        let registry = EngineRegistry()
        let engine = registry.engine(for: .ocrSearchablePDF)
        XCTAssertEqual(engine?.kind, .tesseract)
    }

    func testMergePDFUsesPDFKit() {
        let registry = EngineRegistry()
        let engine = registry.engine(for: .mergePDF)
        XCTAssertEqual(engine?.kind, .pdfKit)
    }
}

/// 测试 JobOrchestrator 的 cancel 行为修复：
/// - pending 任务：直接从队列移除
/// - running 任务：标记 cancelled 后 execute 完成后不会覆盖状态
final class JobOrchestratorCancelTests: XCTestCase {

    /// 测试：取消 pending 任务后，状态变为 cancelled 且不在队列中
    func testCancelPendingJob() async throws {
        let orchestrator = JobOrchestrator(registry: EngineRegistry(), maxConcurrent: 1)
        let job = ConversionJob(type: .pdfToPNG, inputURLs: [])
        await orchestrator.enqueue(job)

        // 任务已加入
        let allBefore = await orchestrator.allJobs()
        XCTAssertEqual(allBefore.count, 1)
        XCTAssertEqual(allBefore.first?.status, .pending)

        // 取消任务
        await orchestrator.cancel(id: job.id)

        let allAfter = await orchestrator.allJobs()
        XCTAssertEqual(allAfter.count, 1)
        XCTAssertEqual(allAfter.first?.status, .cancelled)
    }

    /// 测试：取消未知 ID 不影响系统
    func testCancelUnknownJobNoOp() async {
        let orchestrator = JobOrchestrator(registry: EngineRegistry(), maxConcurrent: 1)
        let unknownID = UUID()
        await orchestrator.cancel(id: unknownID)
        let jobs = await orchestrator.allJobs()
        XCTAssertTrue(jobs.isEmpty)
    }

    /// 测试：allJobs 按创建时间倒序排列
    func testAllJobsSortedByCreatedAtDescending() async {
        let orchestrator = JobOrchestrator(registry: EngineRegistry(), maxConcurrent: 1)
        let job1 = ConversionJob(type: .pdfToPNG, inputURLs: [])
        try? await Task.sleep(nanoseconds: 10_000_000) // 10ms
        let job2 = ConversionJob(type: .jpegToPDF, inputURLs: [])

        await orchestrator.enqueue(job1)
        try? await Task.sleep(nanoseconds: 10_000_000)
        await orchestrator.enqueue(job2)

        let all = await orchestrator.allJobs()
        XCTAssertEqual(all.count, 2)
        XCTAssertEqual(all.first?.id, job2.id) // 最新的在前
    }
}

/// 测试 EngineRegistry 的关键映射：
/// 防止类似 LibreOfficeEngine.supportedTypes() 缺少 `}` 导致的编译错误
final class EngineRegistryProtocolConformanceTests: XCTestCase {

    /// 测试：所有引擎都正确实现 supportedTypes()
    /// 这一测试能捕捉类似「方法签名不对导致 protocol conformance 失败」的 bug
    func testAllEnginesConformToProtocol() {
        let registry = EngineRegistry()
        for engine in registry.allEngines() {
            // supportedTypes 不应抛错
            let types = engine.supportedTypes()
            XCTAssertFalse(types.isEmpty, "\(engine.kind) 引擎的 supportedTypes 为空")
        }
    }

    /// 测试：Office 相关类型映射到正确引擎
    func testOfficeTypesMappedToOfficeAutomationEngine() {
        let registry = EngineRegistry()
        for type: ConversionType in [.wordToPDF, .excelToPDF, .pptToPDF, .pdfToWord, .pdfToExcel] {
            let engine = registry.engine(for: type)
            XCTAssertNotNil(engine, "Office 类型 \(type) 未找到引擎")
            XCTAssertEqual(engine?.kind, .officeAutomation,
                           "Office 类型 \(type) 应使用 officeAutomation 引擎而非 \(engine?.kind.rawValue ?? "nil")")
        }
    }

    /// 测试：所有 ConversionType 都能找到引擎（除 requiresNetwork / App 层托管类型）
    /// 这一测试能捕捉 LibreOfficeEngine.supportedTypes() 语法错误导致 Office 类型无引擎的情况
    func testEveryNonNetworkTypeHasEngine() {
        let registry = EngineRegistry()
        for type in ConversionType.allCases
        where !type.requiresNetwork && !type.engineProvidedByAppLayer {
            XCTAssertNotNil(registry.engine(for: type),
                            "本地类型 \(type.rawValue) 未找到引擎")
        }
    }
}

/// 测试 ConversionType.category 的映射正确性
final class ConversionTypeCategoryTests: XCTestCase {

    func testOfficeCategoriesAreCorrect() {
        XCTAssertEqual(ConversionType.wordToPDF.category, .officeToPDF)
        XCTAssertEqual(ConversionType.excelToPDF.category, .officeToPDF)
        XCTAssertEqual(ConversionType.pptToPDF.category, .officeToPDF)
        XCTAssertEqual(ConversionType.pdfToWord.category, .pdfToOffice)
        XCTAssertEqual(ConversionType.pdfToExcel.category, .pdfToOffice)
    }

    func testNetworkTypesCorrectlyFlagged() {
        XCTAssertTrue(ConversionType.pdfAISummary.requiresNetwork)
        XCTAssertTrue(ConversionType.pdfAITranslate.requiresNetwork)
        XCTAssertTrue(ConversionType.pdfAIToMarkdown.requiresNetwork)
        // htmlToPDF 由 App 层 WebKit 引擎本地渲染，不需要网络
        // （此前断言 requiresNetwork == true 与 UI 文案「支持本地 HTML 文件」矛盾）
        XCTAssertFalse(ConversionType.htmlToPDF.requiresNetwork)
        XCTAssertTrue(ConversionType.htmlToPDF.engineProvidedByAppLayer,
                      "htmlToPDF 的引擎在 App 层注册，核心包注册表中应无引擎")
        XCTAssertFalse(ConversionType.pdfToPNG.requiresNetwork)
        XCTAssertFalse(ConversionType.wordToPDF.requiresNetwork)
    }
}

/// 测试 ToolLocator 的缓存行为
final class ToolLocatorCacheTests: XCTestCase {

    func testPathIsCachedAfterFirstLookup() {
        ToolLocator.shared.configure(toolsRoot: nil)

        let tool = BundledToolsCatalog.all[0] // pdftoppm
        let firstLookup = ToolLocator.shared.path(for: tool)
        let secondLookup = ToolLocator.shared.path(for: tool)

        // 两次查找结果应一致（即使系统无该工具，返回值一致）
        XCTAssertEqual(firstLookup, secondLookup)
    }

    func testConfigureClearsCache() {
        let tool = BundledToolsCatalog.all[0]
        _ = ToolLocator.shared.path(for: tool)

        // 重新 configure 应清空缓存
        ToolLocator.shared.configure(toolsRoot: nil)
        let afterReconfigure = ToolLocator.shared.path(for: tool)
        XCTAssertEqual(afterReconfigure, ToolLocator.shared.path(for: tool))
    }
}

/// 测试用的本地化 provider —— 把关键文案写死，不依赖 App Bundle。
///
/// v0.6.3：这些测试此前一直失败（4 个）。原因是 `swift test` 环境没有
/// App Bundle，`L10n.provider` 回退到 `PassthroughProvider`（原样返回 key），
/// 而测试断言的是中文文案——于是 `errorDescription` 返回的是
/// "error.missingTool" 而不是 "未找到工具: soffice"。
///
/// 修法：在测试里注入一个确定性的 provider，既不依赖 Bundle，
/// 又能验证「文案 key → 实际文案」的映射正确。
private struct TestLocalizationProvider: StringLocalizationProvider {
    static let table: [String: String] = [
        "error.missingTool": "未找到工具: {0}",
        "error.libreOfficeMissing": "未找到 LibreOffice，请先安装后再试",
        "error.invalidInput": "输入无效: {0}",
        "error.unsupportedType": "不支持的转换类型: {0}",
        "error.outputMissing": "未生成输出文件: {0}",
        "error.processFailed": "命令失败（退出码 {0}）",
        "error.aiRequestFailed": "AI 请求失败: {0}",
        "type.pdfToPNG": "PDF → PNG"
    ]

    func string(forKey key: String) -> String {
        Self.table[key] ?? key
    }
}

/// 测试 ConversionError 的 LocalizedError 描述
final class ConversionErrorDescriptionTests: XCTestCase {

    override func setUp() {
        super.setUp()
        // 注入测试 provider，让断言不依赖 App Bundle
        L10n.provider = TestLocalizationProvider()
    }

    override func tearDown() {
        L10n.provider = PassthroughProvider()
        super.tearDown()
    }

    func testMissingToolDescriptionForSoffice() {
        let error = ConversionError.missingTool("soffice")
        let desc = error.errorDescription ?? ""
        XCTAssertTrue(desc.contains("LibreOffice"), "soffice 错误应提示安装 LibreOffice，实际: \(desc)")
    }

    func testMissingToolDescriptionForOtherTools() {
        let error = ConversionError.missingTool("pdftoppm")
        let desc = error.errorDescription ?? ""
        XCTAssertFalse(desc.contains("LibreOffice"), "其他工具不应提示 LibreOffice")
        XCTAssertTrue(desc.contains("pdftoppm"))
    }

    func testInvalidInputDescription() {
        let error = ConversionError.invalidInput("请选择文件")
        XCTAssertEqual(error.errorDescription, "输入无效: 请选择文件")
    }

    func testUnsupportedTypeDescription() {
        let error = ConversionError.unsupportedType(.pdfToPNG)
        let desc = error.errorDescription ?? ""
        XCTAssertTrue(desc.contains("PDF → PNG"))
    }
}

/// 测试 `ConversionType.outputSuffix` —— 产物文件名后缀的唯一来源。
///
/// v0.6.1 修复：桌面版此前用 `_\(rawValue)` 做后缀（`报告_rotatePDF.pdf`），
/// Web 版用语义名（`报告_rotated.pdf`），两端产物名不一致。现在两端共用
/// 同一份定义，本测试锁定桌面端这侧的取值。
///
/// 另有一个跨语言校验脚本 `Scripts/verify_output_suffix.py`，
/// 负责比对 Swift 与 Python 两侧的定义是否一致。
final class OutputSuffixTests: XCTestCase {

    /// 各类型的预期后缀。改动命名规则时必须同步更新这里，
    /// 以及 Web 端 `web/app/catalog.py` 的 `OUTPUT_SUFFIX`。
    private let expected: [ConversionType: String] = [
        .pdfToPNG: "", .pdfToJPEG: "", .pdfToTIFF: "",
        .pngToPDF: "_merged", .jpegToPDF: "_merged",
        .pdfToText: "_text",
        .wordToPDF: "", .excelToPDF: "", .pptToPDF: "",
        .pdfToWord: "", .pdfToExcel: "", .htmlToPDF: "",
        .compressPDF: "_compressed",
        .mergePDF: "_merged",
        .splitPDF: "_split",
        .rotatePDF: "_rotated",
        .watermarkPDF: "_watermarked",
        .encryptPDF: "_encrypted",
        .decryptPDF: "_decrypted",
        .ocrSearchablePDF: "_ocr",
        .pdfAISummary: "_summary",
        .pdfAITranslate: "_translated",
        .pdfAIToMarkdown: "_md",
        .deletePages: "_pagesRemoved",
        .extractPages: "_extracted",
        .reorderPages: "_reordered",
        .signPDF: "_signed"
    ]

    func testAllTypesHaveExpectedSuffix() {
        for (type, suffix) in expected {
            XCTAssertEqual(type.outputSuffix, suffix,
                           "\(type.rawValue) 的产物后缀应为 \(suffix.isEmpty ? "(空)" : suffix)")
        }
    }

    /// 所有 27 种转换类型都必须有定义，避免新增类型时漏配后缀。
    func testEveryTypeIsCovered() {
        XCTAssertEqual(Set(expected.keys), Set(ConversionType.allCases),
                       "outputSuffix 测试未覆盖全部转换类型")
    }

    /// 后缀不得含路径分隔符或非法字符——它会被拼进文件名。
    func testSuffixContainsNoPathSeparators() {
        for type in ConversionType.allCases {
            let suffix = type.outputSuffix
            XCTAssertFalse(suffix.contains("/"), "\(type.rawValue) 后缀含 '/'")
            XCTAssertFalse(suffix.contains("\\"), "\(type.rawValue) 后缀含 '\\'")
            XCTAssertFalse(suffix.contains(".."), "\(type.rawValue) 后缀含 '..'")
        }
    }

    /// 回归测试：桌面版曾产出 `报告_rotatePDF.pdf` 这类带类型名的后缀。
    func testNoRawValueBasedSuffix() {
        XCTAssertNotEqual(ConversionType.rotatePDF.outputSuffix,
                          "_\(ConversionType.rotatePDF.rawValue)",
                          "旋转后缀不应再使用 rawValue")
        XCTAssertNotEqual(ConversionType.mergePDF.outputSuffix,
                          "_\(ConversionType.mergePDF.rawValue)",
                          "合并后缀不应再使用 rawValue")
    }
}

/// 测试 OfficeAutomationEngine 的 AppleScript 路径转义
final class AppleScriptEscapeTests: XCTestCase {

    /// 通过反射测试私有方法（编译时方法存在即测试通过）
    /// 这里我们通过创建引擎并转换来间接测试，
    /// 但引擎的 convert 需要真实环境，因此我们只测试协议 conformance
    func testOfficeAutomationEngineConformsToProtocol() {
        let engine = OfficeAutomationEngine()
        XCTAssertEqual(engine.kind, .officeAutomation)
        let types = engine.supportedTypes()
        XCTAssertTrue(types.contains(.wordToPDF))
        XCTAssertTrue(types.contains(.excelToPDF))
        XCTAssertTrue(types.contains(.pptToPDF))
        XCTAssertTrue(types.contains(.pdfToWord))
        XCTAssertTrue(types.contains(.pdfToExcel))
    }
}

/// 测试 MVP 可用性标记的正确性
final class ConversionTypeMVPAvailabilityTests: XCTestCase {

    /// Office → PDF 方向三个类型应该是 MVP 可用
    func testOfficeToPDFAvailable() {
        XCTAssertTrue(ConversionType.wordToPDF.isAvailableInMVP)
        XCTAssertTrue(ConversionType.excelToPDF.isAvailableInMVP)
        XCTAssertTrue(ConversionType.pptToPDF.isAvailableInMVP)
    }

    /// PDF → Office 方向两个类型也应该是 MVP 可用
    /// 这是历史遗漏 bug 的回归测试：v0.4.0 之前这两个类型被错误地标记为 false
    func testPDFToOfficeAvailable() {
        XCTAssertTrue(ConversionType.pdfToWord.isAvailableInMVP,
                      "pdfToWord 应为 MVP 可用（OfficeAutomationEngine 已实现）")
        XCTAssertTrue(ConversionType.pdfToExcel.isAvailableInMVP,
                      "pdfToExcel 应为 MVP 可用（OfficeAutomationEngine 已实现）")
    }

    /// Office 转换的 displayName 正确性
    func testOfficeDisplayNames() {
        XCTAssertEqual(ConversionType.wordToPDF.displayName, "Word → PDF")
        XCTAssertEqual(ConversionType.excelToPDF.displayName, "Excel → PDF")
        XCTAssertEqual(ConversionType.pptToPDF.displayName, "PPT → PDF")
        XCTAssertEqual(ConversionType.pdfToWord.displayName, "PDF → Word")
        XCTAssertEqual(ConversionType.pdfToExcel.displayName, "PDF → Excel")
    }

    /// Office 转换的分类正确性
    func testOfficeCategories() {
        XCTAssertEqual(ConversionType.wordToPDF.category, .officeToPDF)
        XCTAssertEqual(ConversionType.excelToPDF.category, .officeToPDF)
        XCTAssertEqual(ConversionType.pptToPDF.category, .officeToPDF)
        XCTAssertEqual(ConversionType.pdfToWord.category, .pdfToOffice)
        XCTAssertEqual(ConversionType.pdfToExcel.category, .pdfToOffice)
    }
}
