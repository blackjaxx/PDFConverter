import AppKit
import Foundation
import os

/// 全局日志服务 —— 包装 os.Logger + 内存缓冲区。
///
/// ## 为什么要放在 Core 层？
///
/// v0.6.3 之前，Core 层与 App 层各有一个**同名**的 `AppLogger`：
/// - Core 版：精简（os.Logger + 500 条缓冲 + allEntries/clearBuffer）
/// - App 版：功能更全（多了 versionStream / snapshot / exportAsString）
///
/// 两套实现各自维护，带来的实际后果是**日志分流**：
/// `ProcessRunner`（在 Core 层）记录的命令失败详情落进了 Core 的缓冲区，
/// 而 App 的「设置 → 查看日志」读的是 App 层的缓冲区——用户看不到
/// 子进程失败时的 stderr 与完整命令行。
///
/// 现在只有这一个实现，Core 与 App 共用，所有日志进同一个缓冲区。
/// App 层通过 `typealias` 重导出（见 `PDFConverter/Services/AppLogger.swift`），
/// 因此 `AppLogger.shared.xxx` 的调用方式完全不变。
///
/// ## 为什么 Core 可以依赖 AppKit？
///
/// Core 虽然是 Swift Package，但 `PDFKitEngine`（PDF 渲染）与
/// `OfficeAutomationEngine`（AppleScript 自动化）本来就依赖 AppKit / PDFKit，
/// 因此这里引入 AppKit 并不新增平台约束。
///
/// ## 内存缓冲与版本号
///
/// 内存缓冲区保存最近 N 条日志，方便在 App 内查看（「设置 → 查看日志」）。
/// 每次 `log()` 调用会递增 `version` 并推送到 `versionStream`，
/// `LogStore` 据此做零延迟订阅——没有新日志时零开销，
/// 不必像早期版本那样每秒轮询一次。
///
/// ## 使用示例
/// ```swift
/// AppLogger.shared.info("PDF converted", metadata: ["file": "report.pdf"])
/// AppLogger.shared.error("Process failed", metadata: ["stderr": stderr])
/// ```
public final class AppLogger: @unchecked Sendable {
    public static let shared = AppLogger()

    public let logger = os.Logger(subsystem: "com.local.pdfconverter", category: "general")

    private let bufferSize = 500
    private let bufferLock = NSLock()
    private var buffer: [LogEntry] = []

    /// 单调递增的版本号，每次 log() 调用都 +1
    private let versionLock = NSLock()
    private var _version: UInt64 = 0
    private var version: UInt64 {
        get { versionLock.lock(); defer { versionLock.unlock() }; return _version }
        set { versionLock.lock(); _version = newValue; versionLock.unlock() }
    }

    /// 版本号变化的订阅流（用于 LogStore 智能更新）
    private var versionContinuation: AsyncStream<UInt64>.Continuation?
    public lazy var versionStream: AsyncStream<UInt64> = {
        AsyncStream { continuation in
            self.versionContinuation = continuation
        }
    }()

    /// 一次性快照：返回当前 entries + version
    public struct Snapshot: Sendable {
        public let entries: [LogEntry]
        public let version: UInt64
    }

    public func snapshot() -> Snapshot {
        bufferLock.lock()
        let entries = buffer
        bufferLock.unlock()
        return Snapshot(entries: entries, version: version)
    }

    public struct LogEntry: Identifiable, Sendable {
        public let id = UUID()
        public let timestamp: Date
        public let level: LogLevel
        public let message: String
        public let metadata: [String: String]

        public enum LogLevel: String, Sendable {
            case debug, info, warning, error
        }

        /// SF Symbol 名称（供 SwiftUI 视图使用）
        public var icon: String {
            switch level {
            case .debug: return "ladybug"
            case .info: return "info.circle"
            case .warning: return "exclamationmark.triangle"
            case .error: return "xmark.octagon"
            }
        }

        /// 颜色名（供 SwiftUI 视图使用）
        public var color: String {
            switch level {
            case .debug: return "gray"
            case .info: return "blue"
            case .warning: return "orange"
            case .error: return "red"
            }
        }
    }

    private init() {}

    public func debug(_ message: String, metadata: [String: String] = [:]) {
        log(.debug, message: message, metadata: metadata)
    }

    public func info(_ message: String, metadata: [String: String] = [:]) {
        log(.info, message: message, metadata: metadata)
    }

    public func warning(_ message: String, metadata: [String: String] = [:]) {
        log(.warning, message: message, metadata: metadata)
    }

    public func error(_ message: String, metadata: [String: String] = [:]) {
        log(.error, message: message, metadata: metadata)
    }

    private func log(_ level: LogEntry.LogLevel, message: String, metadata: [String: String]) {
        let entry = LogEntry(timestamp: Date(), level: level, message: message, metadata: metadata)

        // v0.6.3：收紧日志隐私。
        //
        // 此前消息与元数据都以 `privacy: .public` 写进系统统一日志——
        // 而元数据里含**用户文件的完整路径**（如 `/Users/xxx/财务报表.pdf`）。
        // 统一日志在本机是全局可读的，还会被 MDM / EDR 等工具采集，
        // 文件名与目录结构会泄漏给不该看到的人。
        //
        // 现在分级处理：
        // - 消息本体保持 `.public` —— 它是诊断信息（「转换失败」「输入文件不可读」），
        //   不含具体路径，看了就能定位问题
        // - 元数据整体标记为 `.private` —— 里面的路径、文件名、命令参数
        //   在 Console.app 里默认显示为 `<private>`，需要时仍可通过
        //   `log show --info --debug` 配合「私有数据」解锁查看
        //
        // 注意：内存缓冲区（`allEntries()`）里**仍是完整内容**，
        // 用户在「设置 → 查看日志」里看到并主动导出的就是完整数据。
        let metaText = metadata.isEmpty
            ? ""
            : " " + metadata
                .sorted { $0.key < $1.key }
                .map { "\($0.key)=\($0.value)" }
                .joined(separator: " ")

        switch level {
        case .debug: logger.debug("\(message, privacy: .public)\(metaText, privacy: .private)")
        case .info: logger.info("\(message, privacy: .public)\(metaText, privacy: .private)")
        case .warning: logger.warning("\(message, privacy: .public)\(metaText, privacy: .private)")
        case .error: logger.error("\(message, privacy: .public)\(metaText, privacy: .private)")
        }

        bufferLock.lock()
        buffer.append(entry)
        if buffer.count > bufferSize {
            buffer.removeFirst(buffer.count - bufferSize)
        }
        bufferLock.unlock()

        // 递增版本号，通知订阅者（LogStore 据此零延迟刷新）
        version += 1
        versionContinuation?.yield(version)
    }

    public func allEntries() -> [LogEntry] {
        bufferLock.lock()
        defer { bufferLock.unlock() }
        return buffer
    }

    public func clearBuffer() {
        bufferLock.lock()
        buffer.removeAll()
        bufferLock.unlock()
        version += 1
        versionContinuation?.yield(version)
    }

    /// 导出为字符串（用于「保存日志」功能）
    public func exportAsString() -> String {
        let entries = allEntries()
        let formatter = ISO8601DateFormatter()
        formatter.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
        return entries.map { entry in
            let meta = entry.metadata.isEmpty ? "" : " \(entry.metadata)"
            return "[\(formatter.string(from: entry.timestamp))] [\(entry.level.rawValue.uppercased())] \(entry.message)\(meta)"
        }.joined(separator: "\n")
    }

    /// 用 Finder 显示日志文件
    public func revealLogFileInFinder() {
        // macOS 统一日志系统路径
        let logDir = URL(fileURLWithPath: "/var/log/DiagnosticMessages")
        if FileManager.default.fileExists(atPath: logDir.path) {
            NSWorkspace.shared.activateFileViewerSelecting([logDir])
        } else {
            // Fallback: 提示用户用 Console.app
            if let url = URL(string: "file:///Applications/Utilities/Console.app") {
                NSWorkspace.shared.open(url)
            }
        }
    }
}
