import Foundation

/// 异步执行外部命令的工具，是引擎与 CLI 工具之间的桥梁。
///
/// 所有引擎都通过 `ProcessRunner` 来调用外部命令行工具（如 `pdftoppm`、`qpdf`、`gs` 等），
/// 而不是各自封装 `Process` 调用。这样做的目的：
///
/// - **统一错误处理**：所有工具调用的错误都会通过 `processFailed` 统一抛出
/// - **避免死锁**：使用 `readabilityHandler` 实时读取管道数据，而不是等到进程结束后
///   再一次性读取。如果不实时消费管道数据，当输出超过管道缓冲区大小时会导致死锁
/// - **异步封装**：将阻塞式的进程操作封装为 `async throws` 接口，与 Swift 并发模型无缝衔接
///
/// ## 为什么不用 `async/await` 直接包装 `Process`？
/// `Process` 本身不支持 async/await，它的 completion 是回调式的。
/// 这里通过 `withCheckedThrowingContinuation` 将回调桥接到 async/await，
/// 使得引擎可以以同步风格编写异步代码。
public enum ProcessRunner {
    /// 默认的子进程超时时间（秒）。
    ///
    /// v0.6.3 新增。此前 Swift 侧**没有任何超时保护**——遇到卡死的工具
    /// （损坏的 PDF 让 Ghostscript 陷入死循环、网络挂载的输入目录让
    /// pdftoppm 阻塞在 IO）任务会永远挂起，用户只能强杀整个 App。
    ///
    /// 取值与 Web 端的 `PDFCONV_TOOL_TIMEOUT` 默认值一致（600 秒 = 10 分钟），
    /// 两端行为对齐。OCR 大文件、几百页 PDF 的压缩都可能跑很久，
    /// 所以阈值不宜过小。
    public static let defaultTimeout: TimeInterval = 600

    /// 异步执行外部命令，返回完整的 stdout、stderr 和退出码。
    ///
    /// ## 关键设计：readabilityHandler 防死锁
    /// 为什么使用 `readabilityHandler` 而不是 `readDataToEndOfFile()`？
    ///
    /// `readDataToEndOfFile()` 是一个**阻塞**调用——它会一直等待直到管道关闭。
    /// 如果管道缓冲区满了而进程在等待缓冲区被消费，而程序又在等待进程结束再读数据，
    /// 就会进入经典的死锁循环。使用 `readabilityHandler` 可以在数据到达时**实时消费**，
    /// 永远不会阻塞管道，从而避免死锁。
    ///
    /// - Parameters:
    ///   - executable: 可执行文件的 URL
    ///   - arguments: 命令行参数数组（不含程序名本身）
    ///   - environment: 额外的环境变量（会合并到当前进程的环境中）
    ///   - currentDirectory: 子进程的工作目录
    ///   - timeout: 超时秒数。超时后终止子进程并抛出 ``ConversionError/processFailed``。
    ///     传 `nil` 表示不限制（默认，与 Web 端的 `PDFCONV_TOOL_TIMEOUT` 一致为 600 秒）。
    /// - Returns: `(stdout, stderr, exitCode)` 三元组
    /// - Throws: 如果子进程启动失败则抛出错误
    public static func run(
        executable: URL,
        arguments: [String],
        environment: [String: String] = [:],
        currentDirectory: URL? = nil,
        timeout: TimeInterval? = ProcessRunner.defaultTimeout
    ) async throws -> (stdout: String, stderr: String, exitCode: Int32) {
        // v0.6.2 修复：取消功能此前完全失效。
        //
        // 原来的实现用 `withCheckedThrowingContinuation` 桥接 `Process` 的回调，
        // 但这个桥接**不参与 Swift 的结构化取消**——continuation 一旦挂起，
        // 任务的取消状态不会传给它，`Process` 也会继续跑到底。
        // 于是 JobOrchestrator.cancel() 即使调用了 `Task.cancel()`，
        // `pdftoppm` / `gs` / `tesseract` 这些子进程也会一直占用 CPU，
        // 直到自然结束。
        //
        // 现在用 `withTaskCancellationHandler` 包住执行体：
        // 任务被取消时，`onCancel` 闭包会立刻拿到 Process 句柄并 terminate 它，
        // 让「取消」真正中断子进程。
        let holder = ProcessHolder()

        // v0.6.3：加超时保护。
        // 此前 Swift 侧没有超时——遇到卡死的工具（损坏的 PDF 让 gs 陷入死循环、
        // 网络挂载的输入目录让 pdftoppm 阻塞）任务会永远挂起，用户只能强杀 App。
        // Web 侧早有 `PDFCONV_TOOL_TIMEOUT`（默认 600 秒），两端现在对齐。
        let timeoutTask: Task<Void, Never>? = timeout.map { seconds in
            Task {
                try? await Task.sleep(for: .seconds(seconds))
                guard !Task.isCancelled else { return }
                // 先标记再终止：terminationHandler 靠这个标记区分「超时」与「取消」
                holder.markTimedOut()
                holder.terminate()
            }
        }
        defer { timeoutTask?.cancel() }

        return try await withTaskCancellationHandler {
            try await withCheckedThrowingContinuation { continuation in
                let process = Process()
                process.executableURL = executable
                process.arguments = arguments

                // 合并环境变量：基础是当前进程的环境，用户可以追加或覆盖
                var env = ProcessInfo.processInfo.environment
                environment.forEach { env[$0.key] = $0.value }

                // 将工具所在目录加入动态库搜索路径，作为 install_name_tool 的兜底
                let execDir = executable.deletingLastPathComponent().path
                if let existing = env["DYLD_FALLBACK_LIBRARY_PATH"] {
                    env["DYLD_FALLBACK_LIBRARY_PATH"] = "\(execDir):\(existing)"
                } else {
                    let home = NSHomeDirectory()
                    env["DYLD_FALLBACK_LIBRARY_PATH"] = "\(execDir):\(home)/lib:/usr/local/lib:/lib:/usr/lib"
                }

                process.environment = env
                process.currentDirectoryURL = currentDirectory

                let stdoutPipe = Pipe()
                let stderrPipe = Pipe()
                process.standardOutput = stdoutPipe
                process.standardError = stderrPipe

                let stdoutBuffer = OutputBuffer()
                let stderrBuffer = OutputBuffer()

                // readabilityHandler 在有数据到达时被系统调用，实时读取防止缓冲区满导致死锁
                stdoutPipe.fileHandleForReading.readabilityHandler = { handle in
                    let data = handle.availableData
                    if !data.isEmpty {
                        stdoutBuffer.append(data)
                    }
                }

                stderrPipe.fileHandleForReading.readabilityHandler = { handle in
                    let data = handle.availableData
                    if !data.isEmpty {
                        stderrBuffer.append(data)
                    }
                }

                process.terminationHandler = { proc in
                    // 进程结束后，先取消 readabilityHandler 防止继续读取
                    stdoutPipe.fileHandleForReading.readabilityHandler = nil
                    stderrPipe.fileHandleForReading.readabilityHandler = nil

                    // 读取 handler 关闭后管道中剩余的残留数据
                    stdoutBuffer.append(stdoutPipe.fileHandleForReading.readDataToEndOfFile())
                    stderrBuffer.append(stderrPipe.fileHandleForReading.readDataToEndOfFile())

                    let stdout = stdoutBuffer.text()
                    let stderr = stderrBuffer.text()

                    // 取消导致的 terminate 也走这里，用 CancellationError 让上层
                    // 能识别出「这是被取消的」而不是「工具执行失败」。
                    // 注意：这里不能用 `Task.isCancelled`——terminationHandler
                    // 运行在 Process 自己的回调队列上，不在任务并发上下文里，
                    // 该值恒为 false。必须读 holder 的显式取消标记。
                    if holder.wasCancelled {
                        continuation.resume(throwing: CancellationError())
                    } else if holder.wasTimedOut {
                        // v0.6.3：超时与取消要区分开——
                        // 超时是「工具出问题」，要给用户明确的提示；
                        // 取消是「用户主动放弃」，不该报错。
                        continuation.resume(throwing: ConversionError.processFailed(
                            command: ([executable.path] + arguments).joined(separator: " "),
                            exitCode: -1,
                            stderr: "命令超时（\(Int(timeout ?? ProcessRunner.defaultTimeout)) 秒）"
                        ))
                    } else {
                        continuation.resume(returning: (stdout, stderr, proc.terminationStatus))
                    }
                }

                do {
                    try process.run()
                    // 挂上句柄，供取消处理器 terminate
                    holder.attach(process)
                    // 若在 run() 之后、attach 之前任务已被取消，这里补一次检查
                    if Task.isCancelled {
                        holder.markCancelled()
                        holder.terminate()
                    }
                } catch {
                    continuation.resume(throwing: error)
                }
            }
        } onCancel: {
            // 先标记再终止：terminationHandler 需要靠这个标记
            // 区分「被取消」与「正常结束」
            holder.markCancelled()
            holder.terminate()
        }
    }

    /// 执行命令并检查退出码，非零则抛出 `processFailed` 错误。
    ///
    /// 这是引擎中更常用的调用方式——大多数 CLI 工具用退出码来表示成功/失败，
    /// 退出码 0 表示成功，非 0 表示失败。如果失败，错误信息中会包含完整的命令、
    /// 退出码和标准错误输出，方便用户排查。
    ///
    /// - Parameters:
    ///   - executable: 可执行文件 URL
    ///   - arguments: 命令行参数
    ///   - environment: 额外环境变量
    ///   - currentDirectory: 工作目录
    /// - Returns: 标准输出内容（仅退出码 0 时才有意义）
    /// - Throws: 退出码非 0 时抛出 ``ConversionError.processFailed``
    public static func runChecked(
        executable: URL,
        arguments: [String],
        environment: [String: String] = [:],
        currentDirectory: URL? = nil,
        timeout: TimeInterval? = ProcessRunner.defaultTimeout
    ) async throws -> String {
        let result = try await run(
            executable: executable,
            arguments: arguments,
            environment: environment,
            currentDirectory: currentDirectory,
            timeout: timeout
        )
        guard result.exitCode == 0 else {
            // v0.4.5：日志记录失败的进程调用，方便用户查看
            AppLogger.shared.error(
                "Process failed: \(executable.lastPathComponent)",
                metadata: [
                    "exitCode": String(result.exitCode),
                    "stderr": result.stderr.prefix(2000).description,
                    "command": arguments.joined(separator: " ")
                ]
            )
            throw ConversionError.processFailed(
                command: ([executable.path] + arguments).joined(separator: " "),
                exitCode: result.exitCode,
                stderr: result.stderr
            )
        }
        return result.stdout
    }
}

/// 线程安全的输出缓冲区。
///
/// v0.6.2 新增：原先用 `NSMutableData` + 外部 `NSLock` 收集 stdout/stderr，
/// 但 `NSMutableData` 不是 `Sendable`，在 `@Sendable` 闭包
/// （`readabilityHandler` / `terminationHandler`）里捕获会产生
/// Swift 6 语言模式下的编译错误。
///
/// 改为把锁收进类型内部，并持有 `Data`（值类型，Sendable），
/// 既消除警告，也让「加锁 + 追加」变成一次原子操作。
final class OutputBuffer: @unchecked Sendable {
    private let lock = NSLock()
    private var storage = Data()

    /// 追加一段数据（空数据直接忽略）。
    func append(_ data: Data) {
        guard !data.isEmpty else { return }
        lock.lock()
        storage.append(data)
        lock.unlock()
    }

    /// 取当前内容的 UTF-8 文本。
    func text() -> String {
        lock.lock()
        let snapshot = storage
        lock.unlock()
        return String(data: snapshot, encoding: .utf8) ?? ""
    }
}

/// 子进程句柄容器 —— 让取消处理器能拿到正在运行的 `Process` 并终止它。
///
/// v0.6.2 新增：`withTaskCancellationHandler` 的 `onCancel` 闭包是**同步**的，
/// 它拿不到 `withCheckedThrowingContinuation` 内部创建的局部变量。
/// 用这个线程安全的容器把 Process 引用「传递」出去：
///
/// ```swift
/// let holder = ProcessHolder()
/// try await withTaskCancellationHandler {
///     try await withCheckedThrowingContinuation { continuation in
///         let process = Process()
///         try process.run()
///         holder.attach(process)      // ← 交给 holder
///         ...
///     }
/// } onCancel: {
///     holder.terminate()             // ← 取消时终止子进程
/// }
/// ```
///
/// `terminate()` 发的是 SIGTERM，让子进程有机会优雅退出；
/// 若 1 秒后仍未退出，再发 SIGKILL 强制结束——
///
/// 有些工具（尤其 Ghostscript / Tesseract）会忽略 SIGTERM，
/// 只发 SIGTERM 会导致「取消后进程仍在跑」。
final class ProcessHolder: @unchecked Sendable {
    private let lock = NSLock()
    private var process: Process?
    private var isCancelled = false
    private var isTimedOut = false

    /// 记录已启动的子进程。
    func attach(_ process: Process) {
        lock.lock()
        self.process = process
        lock.unlock()
    }

    /// 标记本次执行被取消。
    ///
    /// v0.6.2 修复：原先在 `terminationHandler` 里用 `Task.isCancelled`
    /// 判断是否被取消——但 `terminationHandler` 是在 Process 自己的
    /// 回调队列上执行的，**不在任务的并发上下文里**，此时
    /// `Task.isCancelled` 恒为 false，导致被取消的进程仍被当作
    /// 「正常结束」返回。
    ///
    /// 改用显式标记：取消处理器先 `markCancelled()` 再 terminate，
    /// `terminationHandler` 读这个标记，结果才准确。
    func markCancelled() {
        lock.lock()
        isCancelled = true
        lock.unlock()
    }

    /// 本次执行是否因取消而终止。
    var wasCancelled: Bool {
        lock.lock()
        defer { lock.unlock() }
        return isCancelled
    }

    /// 标记本次执行因超时而终止。
    ///
    /// v0.6.3 新增：超时与取消是两回事——
    /// 超时说明工具或输入有问题，用户需要知道；取消是用户主动放弃。
    func markTimedOut() {
        lock.lock()
        isTimedOut = true
        lock.unlock()
    }

    /// 本次执行是否因超时而终止。
    var wasTimedOut: Bool {
        lock.lock()
        defer { lock.unlock() }
        return isTimedOut
    }

    /// 终止子进程：先 SIGTERM，1 秒后仍未退出则 SIGKILL。
    func terminate() {
        lock.lock()
        let proc = process
        lock.unlock()

        guard let proc, proc.isRunning else { return }

        proc.terminate()  // SIGTERM

        // 等待最多 1 秒；不退出就强制杀掉
        let deadline = Date().addingTimeInterval(1)
        while proc.isRunning && Date() < deadline {
            Thread.sleep(forTimeInterval: 0.05)
        }
        if proc.isRunning {
            kill(proc.processIdentifier, SIGKILL)
        }
    }
}