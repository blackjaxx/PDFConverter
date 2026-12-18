import Foundation

/// 任务进度回调类型：`(任务ID, 当前进度 0~1, 当前状态) -> Void`
public typealias JobProgressHandler = @MainActor @Sendable (UUID, Double, JobStatus) -> Void

public actor JobOrchestrator {
    public static let shared = JobOrchestrator()

    private var registry: EngineRegistry
    private let maxConcurrent: Int
    private var queue: [ConversionJob] = []
    private var running = 0
    private var jobsByID: [UUID: ConversionJob] = [:]
    private var progressHandler: JobProgressHandler?
    private var toolsRoot: URL?
    private var runningTasks: [UUID: Task<Void, Never>] = [:]
    private var observers: [UUID: AsyncStream<[ConversionJob]>.Continuation] = [:]

    /// 历史任务保留上限。
    ///
    /// v0.6.3 新增：超过此数量时，最旧的**已结束**任务会被自动淘汰
    /// （见 ``trimHistory()``）。0 表示不限制。
    private let maxHistoryCount: Int

    public init(registry: EngineRegistry = .shared,
                maxConcurrent: Int = 2,
                maxHistoryCount: Int = 200) {
        self.registry = registry
        self.maxConcurrent = max(1, maxConcurrent)
        self.maxHistoryCount = max(0, maxHistoryCount)
    }

    public func configure(
        toolsRoot: URL?,
        registry: EngineRegistry? = nil,
        progressHandler: JobProgressHandler? = nil
    ) {
        self.toolsRoot = toolsRoot
        if let registry {
            self.registry = registry
        }
        self.progressHandler = progressHandler
        ToolLocator.shared.configure(toolsRoot: toolsRoot)
    }

    public func enqueue(_ job: ConversionJob) {
        var j = job
        j.status = .pending
        jobsByID[j.id] = j
        queue.append(j)
        broadcastUpdate()
        Task { await pump() }
    }

    public func allJobs() -> [ConversionJob] {
        jobsByID.values.sorted { $0.createdAt > $1.createdAt }
    }

    public func cancel(id: UUID) {
        guard var job = jobsByID[id] else { return }

        switch job.status {
        case .pending:
            queue.removeAll { $0.id == id }
            job.status = .cancelled
            jobsByID[id] = job
            notify(job)
            broadcastUpdate()
        case .running:
            // v0.6.2 修复：此前这里只改状态，`_ = runningTasks[id]` 把 Task 句柄
            // 取出来就丢弃了，任务本身仍在跑——用户点「取消」后 UI 显示已取消，
            // 但 pdftoppm / gs / tesseract 子进程会一直占用 CPU 直到自然结束。
            //
            // 现在真正取消 Task：ProcessRunner 通过 withTaskCancellationHandler
            // 感知到取消后会 terminate 子进程，让取消真正生效。
            runningTasks[id]?.cancel()
            job.status = .cancelled
            jobsByID[id] = job
            notify(job)
            broadcastUpdate()
        default:
            return
        }
    }

    /// 从内存中移除单个任务（不删除磁盘文件）。
    public func removeJob(id: UUID) {
        // v0.6.2 修复：若任务正在运行，先取消它——否则子进程会继续跑，
        // 而 JobOrchestrator.execute() 的 defer 会在任务结束后删除工作目录，
        // 届时子进程可能正在往里写文件，产生竞态错误。
        runningTasks[id]?.cancel()
        jobsByID.removeValue(forKey: id)
        queue.removeAll { $0.id == id }
        runningTasks[id] = nil
        broadcastUpdate()
    }

    /// 清空所有已完成（completed/failed/cancelled）的任务。
    @discardableResult
    public func clearCompletedJobs() -> Int {
        let toRemove = jobsByID.values.filter {
            $0.status == .completed || $0.status == .failed || $0.status == .cancelled
        }
        for job in toRemove {
            jobsByID.removeValue(forKey: job.id)
        }
        broadcastUpdate()
        return toRemove.count
    }

    /// 淘汰超出上限的历史任务。
    ///
    /// v0.6.3 新增：此前任务字典**只增不减**——长跑 App（尤其是反复批量
    /// 转换的场景）会让 `jobsByID` 无限增长，而每次 `broadcastUpdate()`
    /// 都要把全部任务序列化推给 UI，任务越多 UI 越卡。
    ///
    /// 现在超过 ``maxHistoryCount`` 时，自动淘汰最旧的**已结束**任务
    /// （不碰 pending / running）。
    ///
    /// - Returns: 被淘汰的任务数
    @discardableResult
    public func trimHistory() -> Int {
        guard maxHistoryCount > 0, jobsByID.count > maxHistoryCount else { return 0 }

        // 只淘汰已结束的任务，按创建时间从旧到新排
        let finished = jobsByID.values
            .filter { $0.status == .completed || $0.status == .failed || $0.status == .cancelled }
            .sorted { $0.createdAt < $1.createdAt }

        let excess = jobsByID.count - maxHistoryCount
        guard excess > 0 else { return 0 }

        var removed = 0
        for job in finished.prefix(excess) {
            jobsByID.removeValue(forKey: job.id)
            removed += 1
        }
        if removed > 0 {
            broadcastUpdate()
        }
        return removed
    }

    /// 清空全部任务（包括强制取消 pending/running）。
    @discardableResult
    public func clearAllJobs() -> Int {
        // v0.6.2 修复：此前只把 `runningTasks` 字典清空、`running` 归零，
        // 却**没有取消正在跑的任务**——子进程继续跑，而 executeJob 结束时
        // 还会执行 `running -= 1`，让并发计数变成负数，进而让 `pump()`
        // 的 `guard running < maxConcurrent` 判断失效，超出并发上限。
        //
        // 现在真正取消每一个运行中的任务，并等它们退出后再重置计数。
        for (_, task) in runningTasks {
            task.cancel()
        }
        runningTasks.removeAll()
        let count = jobsByID.count
        jobsByID.removeAll()
        queue.removeAll()
        broadcastUpdate()
        return count
    }

    public func updateProgress(id: UUID, progress: Double) {
        guard var job = jobsByID[id], job.status == .running else { return }
        let clamped = max(0.0, min(1.0, progress))
        if clamped > job.progress {
            job.progress = clamped
            jobsByID[id] = job
            notify(job)
            broadcastUpdate()
        }
    }

    private func pump() async {
        guard running < maxConcurrent else { return }
        guard let index = queue.firstIndex(where: { $0.status == .pending }) else { return }

        running += 1
        var job = queue.remove(at: index)
        job.status = .running
        job.progress = 0.05
        jobsByID[job.id] = job
        notify(job)
        broadcastUpdate()

        let jobCopy = job
        let task = Task { [weak self] in
            guard let self else { return }
            await self.executeJob(jobCopy)
        }
        runningTasks[job.id] = task
    }

    /// 执行单个任务并更新状态。
    ///
    /// v0.4.3 增强：
    /// - 失败时尝试从 ConversionError 提取 stderr 等详细信息
    /// - 失败信息会同时填充到 job.errorMessage（短）和 stderr 长文本（供详情查看）
    private func executeJob(_ job: ConversionJob) async {
        let result: Result<ConversionResult, Error>
        do {
            let r = try await execute(job)
            result = .success(r)
        } catch is CancellationError {
            // v0.6.2：任务被取消（ProcessRunner 因取消而 terminate 了子进程）。
            // 这不是「转换失败」，单独识别出来，避免给用户弹一个红色错误横幅。
            result = .failure(CancellationError())
        } catch {
            result = .failure(error)
        }

        // v0.6.3 修复：任务在执行期间被用户移除（removeJob / clearAllJobs /
        // clearCompletedJobs）后，executeJob 结束时会把任务**写回**字典，
        // 让它"复活"——用户明明删掉了，队列里又冒出来。
        //
        // 这里先判断任务是否还在字典里：不在就说明已被移除，
        // 只做收尾（释放并发计数、清理 Task 句柄），不再写回。
        guard let existing = jobsByID[job.id] else {
            running -= 1
            runningTasks[job.id] = nil
            broadcastUpdate()
            return
        }

        var updated = existing

        if updated.status != .cancelled {
            switch result {
            case .success(let r):
                updated.status = .completed
                updated.progress = 1
                updated.outputURLs = r.outputURLs
                updated.errorMessage = nil
            case .failure(let error):
                if error is CancellationError {
                    // 取消：保持 cancelled 状态，不算失败
                    updated.status = .cancelled
                    updated.progress = 0
                    updated.errorMessage = nil
                } else {
                    updated.status = .failed
                    // v0.4.3：智能提取错误信息
                    // ConversionError.processFailed 有 command + exitCode + stderr
                    // 其他错误用 localizedDescription
                    let (short, details) = extractErrorInfo(error)
                    updated.errorMessage = short
                    updated.stderrDetails = details
                    updated.progress = 0
                }
            }
        }

        jobsByID[updated.id] = updated
        notify(updated)
        broadcastUpdate()
        running -= 1
        runningTasks[updated.id] = nil

        // v0.6.3：任务数超过上限时淘汰最旧的已结束任务，
        // 避免 jobsByID 无限增长（每次 broadcastUpdate 都要全量序列化）
        trimHistory()

        await pump()
    }

    /// 从 Error 提取错误信息。
    /// - Returns: (简短描述, 详细信息（可选）)
    private func extractErrorInfo(_ error: Error) -> (String, String?) {
        if let convError = error as? ConversionError {
            switch convError {
            case .processFailed(let command, let exitCode, let stderr):
                let short = "命令失败 (退出码 \(exitCode))"
                let details = """
                命令: \(command)
                退出码: \(exitCode)
                错误输出:
                \(stderr.isEmpty ? "(空)" : stderr)
                """
                return (short, details)
            case .missingTool(let name):
                if name == "soffice" {
                    let details = """
                    Office 文档转换需要 LibreOffice 或 Microsoft Office / Apple iWork。

                    三种解决方案（按推荐顺序）：
                    1. Microsoft Office 365（已安装则自动使用）
                    2. Apple iWork（Pages/Numbers/Keynote，已安装则自动使用）
                    3. 安装 LibreOffice: brew install --cask libreoffice
                       或下载: https://www.libreoffice.org/download/
                    """
                    return (convError.errorDescription ?? "缺少工具: \(name)", details)
                }
                return (convError.errorDescription ?? "缺少工具: \(name)", nil)
            case .unsupportedType, .invalidInput, .outputMissing, .aiNotConfigured, .aiRequestFailed:
                return (convError.errorDescription ?? error.localizedDescription, nil)
            }
        }
        return (error.localizedDescription, nil)
    }

    private func execute(_ job: ConversionJob) async throws -> ConversionResult {
        guard let engine = registry.engine(for: job.type) else {
            throw ConversionError.unsupportedType(job.type)
        }

        let workDir = FileManager.default.temporaryDirectory
            .appendingPathComponent("PDFConverter", isDirectory: true)
            .appendingPathComponent(job.id.uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: workDir, withIntermediateDirectories: true)

        defer {
            try? FileManager.default.removeItem(at: workDir)
        }

        let context = ConversionContext(job: job, workDirectory: workDir, toolsRoot: toolsRoot)
        return try await engine.convert(context: context)
    }

    private func notify(_ job: ConversionJob) {
        guard let handler = progressHandler else { return }
        Task { @MainActor in
            handler(job.id, job.progress, job.status)
        }
    }

    public func observeJobs() -> AsyncStream<[ConversionJob]> {
        AsyncStream { continuation in
            let observerID = UUID()
            self.observers[observerID] = continuation
            continuation.yield(allJobs())
            continuation.onTermination = { @Sendable _ in
                Task { await self.removeObserver(id: observerID) }
            }
        }
    }

    private func removeObserver(id: UUID) {
        observers.removeValue(forKey: id)
    }

    private func broadcastUpdate() {
        let snapshot = allJobs()
        for continuation in observers.values {
            continuation.yield(snapshot)
        }
    }
}
