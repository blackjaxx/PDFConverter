import Foundation

/// 本地化语言标识。
///
/// 每个语言用 BCP 47 标签表示（`zh-Hans` / `en` / `ja` …），
/// 与 macOS 系统语言偏好保持一致。
public enum AppLanguage: String, CaseIterable, Codable, Sendable, Identifiable {
    case simplifiedChinese = "zh-Hans"
    case traditionalChinese = "zh-Hant"
    case english = "en"
    case japanese = "ja"
    case korean = "ko"
    case russian = "ru"
    case french = "fr"
    case spanish = "es"
    case german = "de"
    case portugueseBrazil = "pt-BR"
    case italian = "it"

    public var id: String { rawValue }

    /// 该语言在界面菜单中的显示名称，始终使用该语言自己的写法。
    public var displayName: String {
        switch self {
        case .simplifiedChinese: return "简体中文"
        case .traditionalChinese: return "繁體中文"
        case .english: return "English"
        case .japanese: return "日本語"
        case .korean: return "한국어"
        case .russian: return "Русский"
        case .french: return "Français"
        case .spanish: return "Español"
        case .german: return "Deutsch"
        case .portugueseBrazil: return "Português"
        case .italian: return "Italiano"
        }
    }

    /// 语言在菜单中的排序权重，简体中文排最前。
    public var sortOrder: Int {
        switch self {
        case .simplifiedChinese: return 0
        case .traditionalChinese: return 1
        case .english: return 2
        case .japanese: return 3
        case .korean: return 4
        case .russian: return 5
        case .french: return 6
        case .spanish: return 7
        case .german: return 8
        case .portugueseBrazil: return 9
        case .italian: return 10
        }
    }
}

/// 本地化字符串查找器。
///
/// ## 为什么需要注入
///
/// `PDFConverterCore` 是一个 **Swift Package 库目标**，它不持有 App Bundle。
/// 在库里直接调用 `Bundle.main.localizedString(...)` 会拿到库的 bundle 而不是
/// 宿主 App 的 bundle，找不到 `.lproj` 下的语言资源。
///
/// 因此这里把「如何查一个字符串」抽象成协议，由 App 层在启动时注入实现：
/// App 层知道自己的 bundle 位置，可以正确加载 `zh-Hans.lproj` / `en.lproj` 等资源。
///
/// ## 使用方式
///
/// Core 层写：
/// ```swift
/// L10n.text("conversion.start")
/// ```
/// App 层在 `PDFConverterApp.init()` 里注入：
/// ```swift
/// L10n.provider = BundleLocalizationProvider()
/// ```
public enum L10n {
    /// 当前生效的查找器。未注入时回退到「原样返回 key」，
    /// 这样单元测试与命令行工具在没有 App 的情况下也不会崩溃。
    nonisolated(unsafe) public static var provider: StringLocalizationProvider = PassthroughProvider()

    /// 按 key 查一条本地化文案。
    ///
    /// - Parameter key: 文案 key，例如 `"conversion.start"`。
    /// - Returns: 找不到 key 时返回 key 本身，便于在开发期直接暴露缺失。
    public static func text(_ key: String) -> String {
        provider.string(forKey: key)
    }

    /// 按 key 查一条带占位符的本地化文案。
    ///
    /// - Parameters:
    ///   - key: 文案 key。
    ///   - args: 依次替换 `{0}`、`{1}` … 的参数。
    public static func text(_ key: String, _ args: CVarArg...) -> String {
        let template = provider.string(forKey: key)
        return format(template, args)
    }

    /// 按 key 查一条带命名字段的本地化文案。
    ///
    /// - Parameters:
    ///   - key: 文案 key。
    ///   - values: 字段名到值的映射，替换模板中的 `{name}`。
    public static func text(_ key: String, values: [String: String]) -> String {
        let template = provider.string(forKey: key)
        return values.reduce(template) { partial, pair in
            partial.replacingOccurrences(of: "{\(pair.key)}", with: pair.value)
        }
    }

    /// 把模板中的 `{0}`、`{1}` 依次替换为给定参数。
    private static func format(_ template: String, _ args: [CVarArg]) -> String {
        var result = template
        for (index, arg) in args.enumerated() {
            result = result.replacingOccurrences(of: "{\(index)}", with: String(describing: arg))
        }
        return result
    }
}

/// 字符串本地化查找协议。
public protocol StringLocalizationProvider: Sendable {
    /// 返回 key 对应的文案；找不到时返回 key 本身。
    func string(forKey key: String) -> String
}

/// 回退实现：直接返回 key。
///
/// 用于单元测试、`swift test` 等没有 App bundle 的场景，
/// 保证核心包永远不会因为缺少本地化资源而崩溃。
public struct PassthroughProvider: StringLocalizationProvider {
    public init() {}
    public func string(forKey key: String) -> String { key }
}
