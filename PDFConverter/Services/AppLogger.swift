import Foundation
import PDFConverterCore

/// App 层的日志服务 —— 重导出 Core 层的实现。
///
/// v0.6.3：此前 App 层与 Core 层各有一个**同名**的 `AppLogger`，
/// 两套实现各自维护，导致日志分流——Core 层 `ProcessRunner` 记录的命令失败
/// 详情（stderr + 完整命令行）落进了 Core 的缓冲区，而 App 的
/// 「设置 → 查看日志」读的是 App 层的缓冲区，用户根本看不到。
///
/// 现在 Core 层是唯一的实现，App 层通过 typealias 重导出，
/// 这样 `AppLogger.shared.xxx`、`AppLogger.LogEntry` 等调用方式
/// 完全不变，App 层代码无需任何改动。
///
/// 完整实现见：
/// `Packages/PDFConverterCore/Sources/PDFConverterCore/Services/AppLogger.swift`
public typealias AppLogger = PDFConverterCore.AppLogger
