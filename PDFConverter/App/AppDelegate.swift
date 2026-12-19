import AppKit

extension Notification.Name {
    /// 「系统把文件交给应用」事件。
    ///
    /// 触发场景：Dock 图标上拖入文件、用「打开方式 → PDF Converter」打开文件、
    /// 双击已关联到本应用的 PDF。
    static let openExternalFiles = Notification.Name("PDFConverter.openExternalFiles")
}

/// macOS 应用委托 —— 承接「系统把文件交给应用」这个入口。
///
/// SwiftUI 的 `App` 没有直接暴露 `application(_:open:)`，
/// 因此需要用 `@NSApplicationDelegateAdaptor` 把这个委托接回来。
///
/// 这里不直接碰 ViewModel（委托的生命周期比 ViewModel 长，且不该依赖它），
/// 而是通过 `NotificationCenter` 广播，由 ViewModel 订阅——
/// 这样 ViewModel 仍然可以在单元测试里独立构造。
final class AppDelegate: NSObject, NSApplicationDelegate {
    /// 系统要求应用打开若干文件时调用（拖到 Dock 图标上、「打开方式」）。
    func application(_ application: NSApplication, open urls: [URL]) {
        NotificationCenter.default.post(
            name: .openExternalFiles,
            object: nil,
            userInfo: ["urls": urls]
        )
    }
}
