import Foundation
import PDFConverterCore

/// App 层的 DeepSeek AI 引擎，实现 PDF → AI 处理（摘要/翻译/Markdown）的完整流程。
///
/// 处理流程：
/// 1. 验证 DeepSeek API Key 是否已配置（一次性快照，避免转换过程中被清空）
/// 2. 验证输入文件是否为 PDF
/// 3. 使用 `PDFTextExtractor.extractText`（内部调用 pdftotext CLI）提取 PDF 正文
/// 4. 按 `aiMaxInputChars` 限制截断文本
/// 5. 根据转换类型生成提示词（system prompt + user prompt）
/// 6. 通过 `DeepSeekClient` 发送 HTTP 请求到 DeepSeek API
/// 7. 将返回结果保存为 `.md` 文件
///
/// 这是 App 层引擎，不依赖外部 CLI（除了 pdftotext），通过 HTTP 调用云端 AI。
final class AppLLMEngine: ConversionEngine, @unchecked Sendable {
    let kind: EngineKind = .llm

    func supportedTypes() -> Set<ConversionType> {
        [.pdfAISummary, .pdfAITranslate, .pdfAIToMarkdown]
    }

    func convert(context: ConversionContext) async throws -> ConversionResult {
        // 关键修复：在转换开始时一次性快照大模型配置，避免在长任务过程中
        // 用户清除 Key 或修改 baseURL 导致读到不一致状态。
        let snapshot = LLMSettings.snapshot()

        // Ollama 等本地服务商不需要 API Key；
        // 需要 Key 的服务商没配就明确报错，别让请求发出去再失败
        let apiKey = snapshot.apiKey ?? ""
        if snapshot.provider.requiresAPIKey && apiKey.isEmpty {
            throw ConversionError.aiNotConfigured(
                L10n.text("error.aiNotConfigured", snapshot.provider.displayName)
            )
        }

        guard let input = context.job.inputURLs.first else {
            throw ConversionError.invalidInput("请选择一个 PDF 文件")
        }
        guard input.pathExtension.lowercased() == "pdf" else {
            throw ConversionError.invalidInput("AI 功能目前仅支持 PDF 文件")
        }

        let rawText = try await PDFTextExtractor.extractText(from: input, toolsRoot: context.toolsRoot)
        let maxChars = max(1000, context.job.parameters.aiMaxInputChars)
        let (chunk, truncated) = PDFTextExtractor.truncate(rawText, maxChars: maxChars)

        // 使用快照构造客户端，不直接访问 LLMSettings.apiKey
        let client = DeepSeekClient(
            baseURL: snapshot.baseURL,
            apiKey: apiKey,
            model: snapshot.model
        )

        let (system, user, ext) = prompts(for: context.job.type, text: chunk, truncated: truncated, job: context.job)
        let result = try await client.complete(system: system, user: user)

        let outDir = context.job.outputDirectory ?? input.deletingLastPathComponent()
        let stem = input.deletingPathExtension().lastPathComponent
        // v0.6.1：后缀改由 ConversionType.outputSuffix 统一提供，
        // 与 Web 版共用同一份定义，避免两端产物名漂移。
        let suffix = context.job.type.outputSuffix
        // v0.6.2：先写临时文件，成功后再原子替换 ——
        // AI 请求失败时用户原有的摘要文件不会被提前删掉。
        let finalOut = outDir.appendingPathComponent(stem + suffix).appendingPathExtension(ext)
        let out = try context.makeTempOutputURL(suffix: suffix, extension: ext)
        try result.write(to: out, atomically: true, encoding: .utf8)
        try context.commitOutput(out, to: finalOut)

        var logs = "\(snapshot.provider.displayName) model: \(snapshot.model)"
        if truncated { logs += "\n（原文已截断至 \(maxChars) 字符）" }
        return ConversionResult(outputURLs: [finalOut], logs: logs)
    }

    /// 根据转换类型生成不同的系统提示词（system prompt）和用户提示词（user prompt）。
    ///
    /// 三种类型的提示词设计思路：
    /// - **摘要**（.pdfAISummary）：让 AI 扮演文档分析助手，输出结构化摘要和要点列表
    /// - **翻译**（.pdfAITranslate）：让 AI 扮演专业翻译，保持段落结构，专有名词保留原文
    /// - **转 Markdown**（.pdfAIToMarkdown）：让 AI 扮演文档结构化专家，转换为规范的 Markdown
    ///
    /// 所有提示词都强调「不要编造正文中不存在的内容」，避免 AI 产生幻觉。
    /// 当文本被截断时，会在 user prompt 中加入截断提示。
    private func prompts(
        for type: ConversionType,
        text: String,
        truncated: Bool,
        job: ConversionJob
    ) -> (system: String, user: String, ext: String) {
        let truncNote = truncated ? "\n\n[注：以下为截断后的正文片段]" : ""
        let extra = job.parameters.aiCustomInstruction.map { "\n\n用户附加要求：\($0)" } ?? ""

        switch type {
        case .pdfAISummary:
            return (
                "你是专业的文档分析助手。根据用户提供的 PDF 正文，用简洁清晰的中文写出结构化摘要（含要点列表）。不要编造正文中不存在的内容。",
                "请为以下 PDF 正文生成摘要：\(truncNote)\n\n\(text)\(extra)",
                "md"
            )
        case .pdfAITranslate:
            let lang = job.parameters.aiTargetLanguage
            return (
                "你是专业翻译。将用户提供的正文准确翻译为\(lang)，保持段落结构，专有名词可保留原文并在括号注明。",
                "请将以下正文翻译为\(lang)：\(truncNote)\n\n\(text)\(extra)",
                "md"
            )
        case .pdfAIToMarkdown:
            return (
                "你是文档结构化专家。将正文整理为规范的 Markdown（标题、列表、表格尽量还原），不要添加正文中没有的信息。",
                "请将以下 PDF 正文转为 Markdown：\(truncNote)\n\n\(text)\(extra)",
                "md"
            )
        default:
            return ("", text, "txt")
        }
    }
}
