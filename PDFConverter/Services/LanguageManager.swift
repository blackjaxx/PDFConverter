import Combine
import Foundation
import PDFConverterCore

/// 基于 App Bundle 的本地化实现。
///
/// 通过 `Bundle.localizedString(forKey:value:table:)` 查找文案，
/// 语言由系统根据用户的首选语言顺序 + App 内置语言决定。
///
/// 若 key 在当前语言下缺失，`Bundle` 会自动回退到开发语言（`Base` / `zh-Hans`），
/// 再不行就返回 key 本身。
public struct BundleLocalizationProvider: StringLocalizationProvider {
    private let bundle: Bundle
    private let table: String

    public init(bundle: Bundle = .main, table: String = "Localizable") {
        self.bundle = bundle
        self.table = table
    }

    public func string(forKey key: String) -> String {
        // 先用当前语言查找；查不到时让 Bundle 走它自己的回退链（开发语言 → key）。
        bundle.localizedString(forKey: key, value: nil, table: table)
    }
}

/// 应用内语言切换管理器。
///
/// 负责三件事：
/// 1. 记住用户选择的语言（`UserDefaults` 持久化）
/// 2. 把语言偏好同步给系统，让 `Bundle` 的查找行为随之改变
/// 3. 在语言变化时通知界面刷新
///
/// ## 与系统的协同
///
/// macOS 上切换应用内语言的标准做法是同时设置：
/// - `AppleLanguages`（影响 `Bundle` 查找顺序）
/// - `AppleLocale`（影响日期/数字格式）
///
/// 设置后 `Bundle.localizedString` 会按新语言返回对应译文。
@MainActor
public final class LanguageManager: ObservableObject {
    /// 用户当前选择的语言。`nil` 表示跟随系统。
    @Published public private(set) var current: AppLanguage?

    /// 语言变化回调。视图订阅它来触发重绘。
    private var observers: [UUID: () -> Void] = [:]

    private let defaults: UserDefaults
    private let bundle: Bundle

    private static let languageKey = "app.selectedLanguage"

    public init(defaults: UserDefaults = .standard, bundle: Bundle = .main) {
        self.defaults = defaults
        self.bundle = bundle
        // 读取上次保存的选择；语言包缺失时退回 nil（跟随系统）。
        if let raw = defaults.string(forKey: Self.languageKey),
           let lang = AppLanguage(rawValue: raw) {
            self.current = lang
            applyToSystem(lang)
            // 启动时就把文案查找指向已保存的语言，避免界面先闪一下系统语言。
            if let localized = localizedBundle(for: lang) {
                L10n.provider = BundleLocalizationProvider(bundle: localized)
            }
        }
    }

    /// 系统当前实际生效的语言（考虑系统偏好与 App 内选择）。
    ///
    /// 优先使用用户在 App 内显式选择的语言；否则按 `Bundle.preferredLocalizations`
    /// 推断系统语言，若无法匹配到内置语言包则回退简体中文。
    public var effectiveLanguage: AppLanguage {
        if let current { return current }
        let preferred = bundle.preferredLocalizations.map { $0.lowercased() }
        for raw in preferred {
            // 处理 zh-Hans-CN / zh_CN / zh-CN 这类系统写法
            if let lang = Self.match(raw) { return lang }
        }
        return .simplifiedChinese
    }

    /// 切换语言。传 `nil` 表示恢复「跟随系统」。
    public func setLanguage(_ language: AppLanguage?) {
        current = language
        if let language {
            defaults.set(language.rawValue, forKey: Self.languageKey)
            applyToSystem(language)
            // 显式切换文案查找目标，让切换立即生效——不依赖系统偏好缓存的刷新时机。
            if let localized = localizedBundle(for: language) {
                L10n.provider = BundleLocalizationProvider(bundle: localized)
            }
        } else {
            defaults.removeObject(forKey: Self.languageKey)
            applyToSystem(nil)
            // 回到「跟随系统」：交给宿主 bundle 按系统语言自行解析。
            L10n.provider = BundleLocalizationProvider(bundle: bundle)
        }
        notifyObservers()
    }

    /// 注册语言变化观察者，返回可用于取消注册的令牌。
    @discardableResult
    public func observe(_ handler: @escaping () -> Void) -> UUID {
        let token = UUID()
        observers[token] = handler
        return token
    }

    /// 取消注册观察者。
    public func removeObserver(_ token: UUID) {
        observers.removeValue(forKey: token)
    }

    private func notifyObservers() {
        for handler in observers.values { handler() }
    }

    /// 把语言偏好写入系统设置，让系统层面的 UI（日期格式等）也随之改变。
    ///
    /// 文案查找本身不依赖这里——``BundleLocalizationProvider`` 会显式定位到
    /// 目标 `.lproj`，因此切换是确定性的，不受系统偏好缓存时机的影响。
    private func applyToSystem(_ language: AppLanguage?) {
        if let language {
            defaults.set([language.rawValue], forKey: "AppleLanguages")
            defaults.set(language.rawValue, forKey: "AppleLocale")
        } else {
            defaults.removeObject(forKey: "AppleLanguages")
            defaults.removeObject(forKey: "AppleLocale")
        }
    }

    /// 定位到指定语言的 `.lproj` bundle。
    ///
    /// 找不到时返回 `nil`，此时 `BundleLocalizationProvider` 会回退到宿主 bundle，
    /// 由系统按自身规则决定语言（通常是开发语言）。
    func localizedBundle(for language: AppLanguage) -> Bundle? {
        guard let path = bundle.path(forResource: language.rawValue, ofType: "lproj") else {
            return nil
        }
        return Bundle(path: path)
    }

    /// 把系统语言写法（`zh-cn`、`zh-hans-cn`、`pt-br` …）匹配到内置语言。
    private static func match(_ raw: String) -> AppLanguage? {
        let value = raw.lowercased().replacingOccurrences(of: "_", with: "-")
        if value.hasPrefix("zh") {
            // 繁体判定：含 hant / tw / hk / mo
            let traditional = value.contains("hant") || value.contains("tw")
                || value.contains("hk") || value.contains("mo")
            return traditional ? .traditionalChinese : .simplifiedChinese
        }
        if value.hasPrefix("pt") {
            return .portugueseBrazil
        }
        for lang in AppLanguage.allCases where lang.rawValue.lowercased() == value {
            return lang
        }
        // 前缀匹配，处理 zh-cn 这类带地区后缀的情况
        for lang in AppLanguage.allCases where value.hasPrefix(lang.rawValue.lowercased()) {
            return lang
        }
        return nil
    }
}
