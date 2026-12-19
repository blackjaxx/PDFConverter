import Foundation
import PDFConverterCore

/// 大模型服务商。
///
/// ## 为什么要抽象
///
/// 项目原本把 AI 功能硬绑定在 DeepSeek 上：UI 里只有「DeepSeek API Key」，
/// 代码里只有 `deepseek.baseURL` / `deepseek.model`。
/// 但协议层其实**早就是 OpenAI 兼容的**（`POST {baseURL}/v1/chat/completions`），
/// 这意味着换成 OpenAI、Ollama、vLLM、OpenRouter 或任意自建网关，
/// **服务端一行代码都不用改**——只有配置层和界面在绑死。
///
/// 这个枚举把「选谁」这件事显式化：换服务商就是换个枚举值 + 填个地址。
///
/// ## 本地模型
///
/// `ollama` 是重点：它让「AI 摘要 / 翻译 / PDF→Markdown」可以**完全离线**跑——
/// PDF 不出本机，连摘要请求都不发到外网。在合规敏感的场景（法务、医疗、内网）
/// 这是刚需，而不是加分项。
enum LLMProvider: String, CaseIterable, Identifiable, Sendable {
    case deepseek
    case openai
    case ollama
    /// 自定义：BaseURL 与模型名完全由用户填写，用于接自建网关（vLLM、OpenRouter 等）
    case custom

    var id: String { rawValue }

    /// 界面显示名（本地化）。
    var displayName: String {
        L10n.text("provider.\(rawValue)")
    }

    /// 该服务商的默认 BaseURL。
    ///
    /// 注意**都不含 `/v1`**：请求路径统一由客户端拼成 `{baseURL}/v1/chat/completions`。
    /// 如果这里带上 `/v1`，OpenAI 就会变成 `/v1/v1/chat/completions`。
    var defaultBaseURL: String {
        switch self {
        case .deepseek: return "https://api.deepseek.com"
        case .openai: return "https://api.openai.com"
        case .ollama: return "http://localhost:11434"
        case .custom: return ""
        }
    }

    /// 该服务商的默认模型名。
    var defaultModel: String {
        switch self {
        case .deepseek: return "deepseek-chat"
        case .openai: return "gpt-4o-mini"
        case .ollama: return "qwen2.5:7b"
        case .custom: return ""
        }
    }

    /// 是否需要 API Key。
    ///
    /// Ollama 跑在本机，默认不校验 Key，因此这一项为 false——
    /// 否则本地用户会被一个根本不需要的输入框挡住。
    var requiresAPIKey: Bool {
        self != .ollama
    }

    /// 申请 API Key 的页面地址。
    ///
    /// Ollama 与自定义端点返回空串——本地模型不需要 Key，
    /// 自定义端点的申请地址用户自己知道。
    var apiKeyURL: String {
        switch self {
        case .deepseek: return "https://platform.deepseek.com/api_keys"
        case .openai: return "https://platform.openai.com/api-keys"
        case .ollama, .custom: return ""
        }
    }

    /// 是否允许用户修改 BaseURL 与模型名。
    ///
    /// Ollama 的地址通常是本机端口（如 11434），必须允许改；
    /// DeepSeek / OpenAI 的官方地址则固定，避免用户改错导致 404。
    var allowsCustomEndpoint: Bool {
        self == .ollama || self == .custom
    }
}

/// 大模型配置管理：服务商、BaseURL、模型名、API Key。
///
/// 存储策略沿用项目既有约定：
/// - **服务商 / BaseURL / 模型名**：`UserDefaults`（非敏感信息）
/// - **API Key**：系统 **Keychain**（敏感信息），且**按服务商分开存放**——
///   切换服务商不会丢掉上一个服务商的 Key，切回来还能直接用
///
/// Keychain 的 account 用服务商标识（`deepseek` / `openai` / …），
/// service 保持不变，因此旧版本存下的 `apiKey` 条目仍然可以被读到
/// （见 ``KeychainHelper/legacyAccount``）。
enum LLMSettings {
    /// 旧版本（仅 DeepSeek 时代）使用的 Keychain account。
    static let legacyAccount = "apiKey"

    private static let providerKey = "llm.provider"
    private static let baseURLKey = "llm.baseURL"
    private static let modelKey = "llm.model"

    /// 当前服务商。
    static var provider: LLMProvider {
        get {
            let raw = UserDefaults.standard.string(forKey: providerKey) ?? ""
            return LLMProvider(rawValue: raw) ?? .deepseek
        }
        set { UserDefaults.standard.set(newValue.rawValue, forKey: providerKey) }
    }

    /// BaseURL。空字符串时回退到当前服务商的默认值。
    static var baseURL: String {
        get {
            let v = UserDefaults.standard.string(forKey: baseURLKey) ?? ""
            if !v.isEmpty { return v }
            return provider.defaultBaseURL
        }
        set { UserDefaults.standard.set(newValue, forKey: baseURLKey) }
    }

    /// 模型名。空字符串时回退到当前服务商的默认值。
    static var model: String {
        get {
            let v = UserDefaults.standard.string(forKey: modelKey) ?? ""
            if !v.isEmpty { return v }
            return provider.defaultModel
        }
        set { UserDefaults.standard.set(newValue, forKey: modelKey) }
    }

    /// 读取某个服务商的 API Key。
    ///
    /// 对 DeepSeek 额外兼容旧版本的存储位置：旧版把 Key 存在 account=`apiKey`，
    /// 新版按服务商分开存。先读新位置，读不到再回退旧位置，
    /// 这样升级后用户不必重新填 Key。
    static func apiKey(for provider: LLMProvider) -> String? {
        if let key = KeychainHelper.loadAPIKey(for: provider.rawValue), !key.isEmpty {
            return key
        }
        if provider == .deepseek {
            return KeychainHelper.loadAPIKey(for: legacyAccount)
        }
        return nil
    }

    /// 保存 API Key 到 Keychain（按服务商分槽）。
    static func saveAPIKey(_ key: String, for provider: LLMProvider) throws {
        let trimmed = key.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty else {
            try clearAPIKey(for: provider)
            return
        }
        try KeychainHelper.saveAPIKey(trimmed, for: provider.rawValue)
    }

    /// 清除某个服务商的 API Key。
    static func clearAPIKey(for provider: LLMProvider) throws {
        try KeychainHelper.deleteAPIKey(for: provider.rawValue)
        if provider == .deepseek {
            // 旧槽位也一并清掉，避免留下没人用的残留
            try? KeychainHelper.deleteAPIKey(for: legacyAccount)
        }
    }

    /// 当前服务商是否已配置好（Key 存在且非空白；不需要 Key 的服务商恒为 true）。
    static var isConfigured: Bool {
        if !provider.requiresAPIKey { return true }
        guard let key = apiKey(for: provider) else { return false }
        return !key.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
    }

    /// 配置快照，用于在长任务开始时获取一致的配置状态。
    ///
    /// 为什么需要快照？与既有实现同理：
    /// - BaseURL / model 存在 UserDefaults，每次访问直接读取
    /// - API Key 存在 Keychain，每次访问会触发 Keychain 查询
    /// - 如果长任务（如 AI 转换）在执行过程中用户修改了配置，
    ///   直接读取会得到不一致的中间状态（发送请求用旧 URL 但模型名已更新）
    ///
    /// 用 struct 而不是元组：字段超过 2 个时元组会触发 SwiftLint 的
    /// `large_tuple` 规则，而且具名字段在调用处更易读。
    struct Snapshot: Sendable {
        let provider: LLMProvider
        let baseURL: String
        let model: String
        let apiKey: String?
    }

    static func snapshot() -> Snapshot {
        let p = provider
        return Snapshot(provider: p, baseURL: baseURL, model: model, apiKey: apiKey(for: p))
    }

    /// 探测端点上可用的模型列表。
    ///
    /// 调用 OpenAI 兼容的 `GET {baseURL}/v1/models`——Ollama、vLLM、
    /// OpenRouter、DeepSeek 都实现了这个端点，因此**同一个方法通吃所有服务商**。
    /// 对本地模型（Ollama）尤其有用：用户不用去终端抄模型名。
    ///
    /// - Returns: 模型名列表（已排序）；端点不支持该接口时抛错
    static func availableModels() async throws -> [String] {
        let root = baseURL.hasSuffix("/") ? String(baseURL.dropLast()) : baseURL
        guard let url = URL(string: "\(root)/v1/models") else {
            throw ConversionError.aiRequestFailed("无效的 API 地址")
        }
        var request = URLRequest(url: url)
        request.timeoutInterval = 15
        request.setValue("application/json", forHTTPHeaderField: "Accept")
        if let key = apiKey(for: provider), !key.isEmpty {
            request.setValue("Bearer \(key)", forHTTPHeaderField: "Authorization")
        }

        let (data, response) = try await URLSession.shared.data(for: request)
        guard let http = response as? HTTPURLResponse else {
            throw ConversionError.aiRequestFailed("无有效 HTTP 响应")
        }
        guard http.statusCode == 200 else {
            throw ConversionError.aiRequestFailed("HTTP \(http.statusCode)")
        }

        struct ModelsResponse: Decodable {
            struct Item: Decodable { let id: String }
            let data: [Item]
        }
        guard let decoded = try? JSONDecoder().decode(ModelsResponse.self, from: data) else {
            throw ConversionError.aiRequestFailed("无法解析模型列表")
        }
        return decoded.data.map(\.id).sorted()
    }
}
