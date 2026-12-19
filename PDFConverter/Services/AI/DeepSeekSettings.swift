import Foundation

/// DeepSeek 配置的**兼容层** —— 已整体迁移到 ``LLMSettings``。
///
/// 迁移原因：协议层本来就是 OpenAI 兼容的（`{baseURL}/v1/chat/completions`），
/// 真正绑死 DeepSeek 的只有配置层与界面。现在服务商可以在
/// DeepSeek / OpenAI / Ollama / 自定义兼容端点之间切换，
/// 配置文件自然也该跟着改。
///
/// 这里保留一个薄封装，是为了不破坏可能仍在引用它的旧代码；
/// 新代码请直接用 ``LLMSettings``。
@available(*, deprecated, message: "已迁移到 LLMSettings，请改用 LLMSettings")
enum DeepSeekSettings {
    /// 指向 DeepSeek 的 BaseURL。
    static var baseURL: String {
        get { LLMSettings.baseURL }
        set { LLMSettings.baseURL = newValue }
    }

    /// 模型名称。
    static var model: String {
        get { LLMSettings.model }
        set { LLMSettings.model = newValue }
    }

    /// API Key（当前服务商的槽位）。
    static var apiKey: String? {
        LLMSettings.apiKey(for: .deepseek)
    }

    /// 是否已配置好。
    static var isConfigured: Bool {
        LLMSettings.isConfigured
    }

    /// 保存 API Key。
    static func saveAPIKey(_ key: String) throws {
        try LLMSettings.saveAPIKey(key, for: .deepseek)
    }

    /// 清除 API Key。
    static func clearAPIKey() throws {
        try LLMSettings.clearAPIKey(for: .deepseek)
    }

    /// 配置快照。
    static func snapshot() -> (baseURL: String, model: String, apiKey: String?) {
        let s = LLMSettings.snapshot()
        return (s.baseURL, s.model, s.apiKey)
    }
}
