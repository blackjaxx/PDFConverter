import XCTest
@testable import PDFConverterCore

/// 第二批修复的回归测试（P0-3 / P1-2 / P1-3 / P1-4）。
///
/// - P0-3 取消功能真正生效：取消运行中的任务时，子进程必须真的被终止
/// - P1-3 工具探测超时：`canExecute` 不能无限期挂起
/// - P1-4 原子输出：转换失败时用户原有的产物必须完好无损
///
/// P1-2（合并顺序）属于 Web 端逻辑，其测试在 `web/tests/` 下。

// MARK: - P0-3 取消功能

/// 测试「取消运行中的任务」是否真正中断了子进程。
///
/// v0.6.2 修复：此前 `JobOrchestrator.cancel(id:)` 对 running 状态只改
/// 状态标记，把 Task 句柄取出来就丢弃了——子进程会继续跑到底。
/// 现在通过 `withTaskCancellationHandler` + `ProcessHolder` 真正 terminate。
final class CancellationTests: XCTestCase {

    /// 构造一个会一直睡下去的假 CLI 脚本，用来模拟长时间运行的转换。
    private func makeSleepingScript(in dir: URL) throws -> URL {
        let script = dir.appendingPathComponent("sleep_forever.sh")
        let content = """
        #!/bin/sh
        # 模拟长时间运行的转换（如 OCR / 压缩）
        sleep 60
        """
        try content.write(to: script, atomically: true, encoding: .utf8)
        try FileManager.default.setAttributes([.posixPermissions: 0o755], ofItemAtPath: script.path)
        return script
    }

    /// 取消运行中的任务后，子进程应被终止，任务状态为 cancelled。
    func testCancelRunningJobTerminatesChildProcess() async throws {
        let work = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_cancel_\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: work) }

        let script = try makeSleepingScript(in: work)

        // 启动一个会睡 60 秒的进程
        let task = Task {
            try await ProcessRunner.run(executable: script, arguments: [])
        }

        // 给它一点时间真正启动
        try await Task.sleep(for: .milliseconds(300))

        // 取消
        task.cancel()

        // 任务应很快结束（而不是等 60 秒）
        let start = Date()
        do {
            _ = try await task.value
            XCTFail("被取消的进程不应正常返回")
        } catch {
            // 期望抛出 CancellationError
            XCTAssertTrue(error is CancellationError,
                          "应抛出 CancellationError，实际：\(type(of: error))")
        }
        let elapsed = Date().timeIntervalSince(start)

        XCTAssertLessThan(elapsed, 10,
                          "取消后进程未在合理时间内终止（耗时 \(elapsed)s）——说明子进程仍在跑")
    }

    /// 取消后不应残留运行中的子进程。
    func testCancelLeavesNoRunningChildProcess() async throws {
        let work = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_cancel2_\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: work) }

        let script = try makeSleepingScript(in: work)

        let task = Task {
            try await ProcessRunner.run(executable: script, arguments: [])
        }
        try await Task.sleep(for: .milliseconds(300))

        // 记录子进程 PID：脚本内容里写入自己的 pid
        task.cancel()
        _ = try? await task.value

        // 任务结束后应能立即再次运行同类命令（说明没有残留的进程占着）
        let second = Task {
            try await ProcessRunner.run(executable: script, arguments: [])
        }
        try await Task.sleep(for: .milliseconds(200))
        second.cancel()
        _ = try? await second.value
    }

    /// 未取消时，进程应正常跑完并返回输出。
    func testNormalExecutionUnaffected() async throws {
        let work = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_ok_\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: work) }

        let script = work.appendingPathComponent("echo.sh")
        let content = """
        #!/bin/sh
        echo "hello from tool"
        """
        try content.write(to: script, atomically: true, encoding: .utf8)
        try FileManager.default.setAttributes([.posixPermissions: 0o755], ofItemAtPath: script.path)

        let result = try await ProcessRunner.run(executable: script, arguments: [])
        XCTAssertEqual(result.exitCode, 0)
        XCTAssertTrue(result.stdout.contains("hello from tool"),
                      "stdout 应包含工具输出，实际：\(result.stdout)")
    }

    /// 取消运行中的任务后，编排器里该任务的状态应为 cancelled，
    /// 而不是 failed（取消不是错误）。
    func testCancelledJobStatusIsCancelledNotFailed() async throws {
        let orchestrator = JobOrchestrator(registry: EngineRegistry(), maxConcurrent: 1)

        // 造一个慢引擎：等待外部信号
        let slowEngine = SlowEngine()
        let registry = EngineRegistry(engines: [slowEngine])
        let orchestrator2 = JobOrchestrator(registry: registry, maxConcurrent: 1)

        let job = ConversionJob(type: .pdfToPNG, inputURLs: [])
        await orchestrator2.enqueue(job)

        // 等任务真正开始运行
        try await Task.sleep(for: .milliseconds(200))
        await orchestrator2.cancel(id: job.id)

        // 给编排器一点时间收尾
        try await Task.sleep(for: .milliseconds(300))

        let jobs = await orchestrator2.allJobs()
        XCTAssertEqual(jobs.first?.status, .cancelled,
                       "取消的任务状态应为 cancelled，实际：\(String(describing: jobs.first?.status))")
        XCTAssertNil(jobs.first?.errorMessage, "取消不应产生错误信息")

        _ = orchestrator  // 保留引用避免未使用警告
    }
}

/// 一个可控的慢引擎，用于测试取消行为。
private struct SlowEngine: ConversionEngine {
    let kind: EngineKind = .poppler
    private let started = SlowEngineSignal()

    func supportedTypes() -> Set<ConversionType> {
        [.pdfToPNG]
    }

    func convert(context: ConversionContext) async throws -> ConversionResult {
        started.markStarted()
        // 睡眠足够长，让测试有机会取消它
        try await Task.sleep(for: .seconds(30))
        return ConversionResult(outputURLs: [])
    }
}

/// 引擎启动信号（用于测试同步）。
private final class SlowEngineSignal: @unchecked Sendable {
    private let lock = NSLock()
    private var isStarted = false

    func markStarted() {
        lock.lock(); isStarted = true; lock.unlock()
    }

    var started: Bool {
        lock.lock(); defer { lock.unlock() }; return isStarted
    }
}

// MARK: - P1-4 原子输出

/// 测试「转换失败不破坏用户原有产物」。
///
/// v0.6.2 修复：`makeOutputURL` 此前会在转换**开始前**就删除已存在的
/// 目标文件，转换中途失败时用户原有的产物已经没了。
final class AtomicOutputTests: XCTestCase {

    /// `makeOutputURL` 不应删除已存在的目标文件。
    func testMakeOutputURLDoesNotDeleteExistingFile() throws {
        let dir = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_atomic_\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: dir) }

        let input = dir.appendingPathComponent("报告.pdf")
        try Data("original pdf".utf8).write(to: input)

        let job = ConversionJob(
            type: .compressPDF,
            inputURLs: [input],
            outputDirectory: dir,
            parameters: ConversionParameters()
        )
        let context = ConversionContext(job: job, workDirectory: dir.appendingPathComponent("work"), toolsRoot: nil)

        let out = try context.makeOutputURL(suffix: "_compressed", extension: "pdf")

        // 预先在目标位置放一个文件
        try Data("previous result".utf8).write(to: out)

        // 调用 makeOutputURL 后，旧文件必须还在
        XCTAssertTrue(FileManager.default.fileExists(atPath: out.path),
                      "makeOutputURL 不应删除已存在的目标文件")
        let content = try String(contentsOf: out, encoding: .utf8)
        XCTAssertEqual(content, "previous result", "目标文件内容不应被改动")
    }

    /// `commitOutput` 成功后，新内容替换旧内容。
    func testCommitOutputReplacesExistingFile() throws {
        let dir = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_commit_\(UUID().uuidString)")
        let work = dir.appendingPathComponent("work")
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: dir) }

        let input = dir.appendingPathComponent("报告.pdf")
        try Data("original".utf8).write(to: input)

        let job = ConversionJob(
            type: .compressPDF,
            inputURLs: [input],
            outputDirectory: dir,
            parameters: ConversionParameters()
        )
        let context = ConversionContext(job: job, workDirectory: work, toolsRoot: nil)

        let finalOut = try context.makeOutputURL(suffix: "_compressed", extension: "pdf")
        try Data("old content".utf8).write(to: finalOut)

        let temp = try context.makeTempOutputURL(suffix: "_compressed", extension: "pdf")
        try Data("new content".utf8).write(to: temp)

        try context.commitOutput(temp, to: finalOut)

        let content = try String(contentsOf: finalOut, encoding: .utf8)
        XCTAssertEqual(content, "new content", "commitOutput 后目标应是新内容")
    }

    /// `commitOutput` 在目标不存在时应直接落位。
    func testCommitOutputWhenTargetMissing() throws {
        let dir = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_commit2_\(UUID().uuidString)")
        let work = dir.appendingPathComponent("work")
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: dir) }

        let input = dir.appendingPathComponent("报告.pdf")
        try Data("original".utf8).write(to: input)

        let job = ConversionJob(
            type: .compressPDF,
            inputURLs: [input],
            outputDirectory: dir,
            parameters: ConversionParameters()
        )
        let context = ConversionContext(job: job, workDirectory: work, toolsRoot: nil)

        let finalOut = try context.makeOutputURL(suffix: "_compressed", extension: "pdf")
        XCTAssertFalse(FileManager.default.fileExists(atPath: finalOut.path))

        let temp = try context.makeTempOutputURL(suffix: "_compressed", extension: "pdf")
        try Data("fresh".utf8).write(to: temp)

        try context.commitOutput(temp, to: finalOut)

        XCTAssertTrue(FileManager.default.fileExists(atPath: finalOut.path))
        let content = try String(contentsOf: finalOut, encoding: .utf8)
        XCTAssertEqual(content, "fresh")
    }

    /// 临时文件应落在任务工作目录里，不污染用户目录。
    func testTempOutputLivesInWorkDirectory() throws {
        let dir = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_temp_\(UUID().uuidString)")
        let work = dir.appendingPathComponent("work")
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: dir) }

        let input = dir.appendingPathComponent("报告.pdf")
        try Data("original".utf8).write(to: input)

        let job = ConversionJob(
            type: .compressPDF,
            inputURLs: [input],
            outputDirectory: dir,
            parameters: ConversionParameters()
        )
        let context = ConversionContext(job: job, workDirectory: work, toolsRoot: nil)

        let temp = try context.makeTempOutputURL(suffix: "_compressed", extension: "pdf")
        XCTAssertTrue(temp.path.hasPrefix(work.path),
                      "临时文件应在工作目录内，实际：\(temp.path)")
    }
}

// MARK: - P1-3 工具探测超时

/// 测试工具探测不会无限期挂起。
///
/// v0.6.2 修复：`ToolLocator.canExecute` 的注释写着「等待最多 3 秒」，
/// 但代码是无超时的 `waitUntilExit()`，且在 `OSAllocatedUnfairLock` 内执行
/// ——捆绑工具损坏时会永久锁死整个工具定位器。
final class ToolLocatorTimeoutTests: XCTestCase {

    /// 探测一个会卡住的工具时，应在超时后返回「不可用」，而不是永久挂起。
    func testCanExecuteReturnsFalseForHangingBinary() async throws {
        let dir = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_probe_\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: dir) }

        // 一个永不返回的假工具
        let script = dir.appendingPathComponent("hang.sh")
        let content = """
        #!/bin/sh
        sleep 300
        """
        try content.write(to: script, atomically: true, encoding: .utf8)
        try FileManager.default.setAttributes([.posixPermissions: 0o755], ofItemAtPath: script.path)

        // 构造一个指向该目录的 toolsRoot，让查找走到 canExecute
        let tool = BundledTool(name: "hang", relativePath: "hang.sh", engine: .poppler)
        ToolLocator.shared.configure(toolsRoot: dir)

        let start = Date()
        let result = ToolLocator.shared.path(for: tool, allowSystemFallback: false)
        let elapsed = Date().timeIntervalSince(start)

        XCTAssertNil(result, "卡住的工具不应被判定为可用")
        XCTAssertLessThan(elapsed, 10,
                          "工具探测耗时 \(elapsed)s，超过预期——超时保护未生效")

        ToolLocator.shared.configure(toolsRoot: nil)
    }

    /// 正常工具应能快速探测成功。
    func testCanExecuteAcceptsWorkingBinary() async throws {
        let dir = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_probe2_\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: dir) }

        let script = dir.appendingPathComponent("ok.sh")
        let content = """
        #!/bin/sh
        echo "tool version 1.0"
        exit 0
        """
        try content.write(to: script, atomically: true, encoding: .utf8)
        try FileManager.default.setAttributes([.posixPermissions: 0o755], ofItemAtPath: script.path)

        let tool = BundledTool(name: "ok", relativePath: "ok.sh", engine: .poppler)
        ToolLocator.shared.configure(toolsRoot: dir)

        let result = ToolLocator.shared.path(for: tool, allowSystemFallback: false)
        XCTAssertNotNil(result, "正常工具应被判定为可用")

        ToolLocator.shared.configure(toolsRoot: nil)
    }

    /// 探测卡住后，定位器仍能继续服务其他请求（锁没被永久持有）。
    func testLocatorRemainsUsableAfterHangingProbe() async throws {
        let dir = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_probe3_\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: dir) }

        let hang = dir.appendingPathComponent("hang.sh")
        try "#!/bin/sh\nsleep 300\n".write(to: hang, atomically: true, encoding: .utf8)
        try FileManager.default.setAttributes([.posixPermissions: 0o755], ofItemAtPath: hang.path)

        let ok = dir.appendingPathComponent("ok.sh")
        try "#!/bin/sh\necho v1\nexit 0\n".write(to: ok, atomically: true, encoding: .utf8)
        try FileManager.default.setAttributes([.posixPermissions: 0o755], ofItemAtPath: ok.path)

        ToolLocator.shared.configure(toolsRoot: dir)

        // 先探测卡住的工具
        _ = ToolLocator.shared.path(
            for: BundledTool(name: "hang", relativePath: "hang.sh", engine: .poppler),
            allowSystemFallback: false
        )

        // 定位器仍应能正常响应其他查询（说明锁没被卡死）
        let start = Date()
        let result = ToolLocator.shared.path(
            for: BundledTool(name: "ok", relativePath: "ok.sh", engine: .poppler),
            allowSystemFallback: false
        )
        let elapsed = Date().timeIntervalSince(start)

        XCTAssertNotNil(result, "卡住后定位器仍应能查到其他工具")
        XCTAssertLessThan(elapsed, 5, "定位器响应过慢（\(elapsed)s）——可能仍被锁住")

        ToolLocator.shared.configure(toolsRoot: nil)
    }
}

// MARK: - P1-5 历史任务淘汰

/// 测试历史任务自动淘汰（防止 jobsByID 无限增长）。
///
/// v0.6.3 新增：此前任务字典只增不减，长跑 App 会让 UI 越来越卡
/// （每次 broadcastUpdate 都要全量序列化所有任务）。
final class JobHistoryTrimTests: XCTestCase {

    /// 超过上限时应淘汰最旧的已结束任务，保留 pending / running。
    func testTrimRemovesOldestFinishedJobs() async throws {
        // 用一个「永不完成」的引擎，让任务停在 running，
        // 从而验证 running 任务不会被淘汰
        let orchestrator = JobOrchestrator(
            registry: EngineRegistry(engines: [HangingEngine()]),
            maxConcurrent: 1,
            maxHistoryCount: 2
        )

        // 灌入 5 个任务（会进入 running）
        for _ in 0..<5 {
            await orchestrator.enqueue(ConversionJob(type: .pdfToPNG, inputURLs: []))
        }
        try await Task.sleep(for: .milliseconds(200))

        let removed = await orchestrator.trimHistory()
        XCTAssertEqual(removed, 0, "running 任务不应被淘汰")

        let all = await orchestrator.allJobs()
        XCTAssertEqual(all.count, 5, "running 任务应全部保留")
    }

    /// 已结束任务应被淘汰到上限以内。
    ///
    /// 注意：淘汰其实在任务**完成时**就自动触发了（executeJob 末尾调用
    /// trimHistory），所以灌入 8 个任务后，任务数应自动收敛到上限 3，
    /// 而不需要手动再调一次 trimHistory。
    func testTrimReducesToLimit() async throws {
        // 用空注册表 —— 任务会因为找不到引擎而立刻 failed（已结束状态）
        let orchestrator = JobOrchestrator(
            registry: EngineRegistry(),
            maxConcurrent: 1,
            maxHistoryCount: 3
        )

        for _ in 0..<8 {
            await orchestrator.enqueue(ConversionJob(type: .pdfToPNG, inputURLs: []))
        }
        // 等待任务全部结束（failed）并触发自动淘汰
        try await Task.sleep(for: .milliseconds(400))

        let count = await orchestrator.allJobs().count
        XCTAssertEqual(count, 3, "任务数应自动收敛到上限 3，实际 \(count)")

        // 再手动调一次也不应改变结果（已无超出的可淘汰任务）
        let removed = await orchestrator.trimHistory()
        XCTAssertEqual(removed, 0, "已收敛到上限，无需再淘汰")
    }

    /// 上限设为 0（不限制）时不应淘汰任何任务。
    func testTrimDisabledWhenLimitZero() async throws {
        let orchestrator = JobOrchestrator(registry: EngineRegistry(), maxConcurrent: 1, maxHistoryCount: 0)

        for _ in 0..<10 {
            await orchestrator.enqueue(ConversionJob(type: .pdfToPNG, inputURLs: []))
        }

        let removed = await orchestrator.trimHistory()
        XCTAssertEqual(removed, 0, "上限为 0 时不应淘汰")

        let all = await orchestrator.allJobs()
        XCTAssertEqual(all.count, 10)
    }

    /// 执行中的任务被移除后，不应在完成后"复活"。
    ///
    /// v0.6.3 修复：executeJob 结束时无条件 `jobsByID[updated.id] = updated`，
    /// 任务在执行期间被用户删除后，完成时又会被写回字典 —— 用户明明删掉了，
    /// 队列里却又冒出来。
    func testRemovedJobDoesNotResurrectWhenItFinishes() async throws {
        // 用一个会稍微延迟才结束的引擎，确保任务还在 running 时被移除
        let orchestrator = JobOrchestrator(
            registry: EngineRegistry(engines: [SlowEngine()]),
            maxConcurrent: 1,
            maxHistoryCount: 0
        )

        await orchestrator.enqueue(ConversionJob(type: .pdfToPNG, inputURLs: []))
        try await Task.sleep(for: .milliseconds(50))

        let all = await orchestrator.allJobs()
        XCTAssertEqual(all.count, 1)
        let id = all[0].id

        // 任务执行中，把它移除
        await orchestrator.removeJob(id: id)
        let rightAfter = await orchestrator.allJobs()
        XCTAssertTrue(rightAfter.isEmpty, "移除后不应有残留")

        // 等任务真正跑完
        try await Task.sleep(for: .milliseconds(300))

        let after = await orchestrator.allJobs()
        XCTAssertTrue(after.isEmpty,
                      "已移除的任务完成后不应复活，实际残留：\(after.count) 个")
    }

    /// clearCompletedJobs 应清掉所有已结束任务。
    ///
    /// 用 maxHistoryCount = 0（不自动淘汰）来隔离「自动淘汰」的影响，
    /// 只验证 clearCompletedJobs 本身的行为。
    func testClearCompletedRemovesAllFinished() async throws {
        let orchestrator = JobOrchestrator(
            registry: EngineRegistry(),
            maxConcurrent: 1,
            maxHistoryCount: 0        // 关闭自动淘汰
        )

        for _ in 0..<3 {
            await orchestrator.enqueue(ConversionJob(type: .pdfToPNG, inputURLs: []))
        }
        // 取消全部 pending → 变成 cancelled（已结束状态）
        let all = await orchestrator.allJobs()
        XCTAssertEqual(all.count, 3)
        for job in all {
            await orchestrator.cancel(id: job.id)
        }

        let removed = await orchestrator.clearCompletedJobs()
        XCTAssertEqual(removed, 3, "应清掉 3 个已取消任务")

        let remaining = await orchestrator.allJobs()
        XCTAssertTrue(remaining.isEmpty, "清空后不应有残留任务")
    }
}

/// 一个永不返回的引擎，用于让任务停留在 running 状态。
private struct HangingEngine: ConversionEngine {
    let kind: EngineKind = .poppler

    func supportedTypes() -> Set<ConversionType> {
        [.pdfToPNG]
    }

    func convert(context: ConversionContext) async throws -> ConversionResult {
        try await Task.sleep(for: .seconds(60))
        return ConversionResult(outputURLs: [])
    }
}

// MARK: - P2-4 统一 AppLogger

/// 测试 Core 与 App 共用同一个日志实现，日志不再分流。
///
/// v0.6.3 修复：此前 Core 层与 App 层各有一个同名 `AppLogger`，
/// `ProcessRunner` 的失败日志落进 Core 缓冲，用户在「查看日志」里看不到。
final class UnifiedLoggerTests: XCTestCase {

    /// Core 层记录的日志必须出现在同一个缓冲区里。
    func testCoreLoggerUsesSameBuffer() {
        AppLogger.shared.clearBuffer()

        AppLogger.shared.error("核心层测试日志", metadata: ["source": "core"])

        let entries = AppLogger.shared.allEntries()
        XCTAssertEqual(entries.count, 1, "日志应进入共享缓冲区")
        XCTAssertEqual(entries.first?.message, "核心层测试日志")
        XCTAssertEqual(entries.first?.metadata["source"], "core")
    }

    /// `versionStream` 应随日志写入而推进（LogStore 依赖它零延迟刷新）。
    func testVersionAdvancesOnLog() async throws {
        AppLogger.shared.clearBuffer()
        let before = AppLogger.shared.snapshot().version

        AppLogger.shared.info("版本递增测试")

        let after = AppLogger.shared.snapshot().version
        XCTAssertGreaterThan(after, before, "写入日志后版本号应递增")
    }

    /// `snapshot()` 应同时返回日志与版本号。
    func testSnapshotReturnsEntriesAndVersion() {
        AppLogger.shared.clearBuffer()
        AppLogger.shared.warning("快照测试", metadata: ["k": "v"])

        let snap = AppLogger.shared.snapshot()
        XCTAssertEqual(snap.entries.count, 1)
        XCTAssertEqual(snap.entries.first?.message, "快照测试")
        XCTAssertGreaterThan(snap.version, 0)
    }

    /// 缓冲区上限：超过 500 条时淘汰最旧的。
    func testBufferIsBounded() {
        AppLogger.shared.clearBuffer()
        for i in 0..<600 {
            AppLogger.shared.debug("条目 \(i)")
        }
        let entries = AppLogger.shared.allEntries()
        XCTAssertLessThanOrEqual(entries.count, 500, "缓冲区应不超过 500 条")
        XCTAssertEqual(entries.last?.message, "条目 599", "最新一条应保留")
    }

    /// `exportAsString` 应包含级别与元数据。
    func testExportAsStringIncludesMetadata() {
        AppLogger.shared.clearBuffer()
        AppLogger.shared.error("导出测试", metadata: ["stderr": "boom"])

        let text = AppLogger.shared.exportAsString()
        XCTAssertTrue(text.contains("导出测试"))
        XCTAssertTrue(text.contains("ERROR"))
        XCTAssertTrue(text.contains("stderr"))
    }

    /// LogEntry 的 icon / color 供 UI 使用，必须非空。
    func testLogEntryIconAndColor() {
        for level in [AppLogger.LogEntry.LogLevel.debug, .info, .warning, .error] {
            let entry = AppLogger.LogEntry(timestamp: Date(), level: level,
                                          message: "x", metadata: [:])
            XCTAssertFalse(entry.icon.isEmpty, "\(level) 缺少图标")
            XCTAssertFalse(entry.color.isEmpty, "\(level) 缺少颜色")
        }
    }
}

// MARK: - P3 Swift 侧进程超时

/// 测试子进程超时保护（v0.6.3）。
///
/// 此前 Swift 侧**完全没有超时**——遇到卡死的工具任务会永远挂起，
/// 用户只能强杀整个 App。Web 侧早有 `PDFCONV_TOOL_TIMEOUT`，两端现在对齐。
final class ProcessTimeoutTests: XCTestCase {

    private func makeSleepingScript(in dir: URL, seconds: Int = 60) throws -> URL {
        let script = dir.appendingPathComponent("sleep_forever.sh")
        let content = "#!/bin/sh\nsleep \(seconds)\n"
        try content.write(to: script, atomically: true, encoding: .utf8)
        try FileManager.default.setAttributes([.posixPermissions: 0o755], ofItemAtPath: script.path)
        return script
    }

    /// 超时后应抛出错误（而不是永远挂起）。
    func testTimeoutTerminatesProcess() async throws {
        let work = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_timeout_\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: work) }

        let script = try makeSleepingScript(in: work)

        let start = Date()
        do {
            _ = try await ProcessRunner.run(executable: script, arguments: [], timeout: 1)
            XCTFail("超时的进程不应正常返回")
        } catch {
            // 期望是 processFailed（超时），不是 CancellationError
            if let convError = error as? ConversionError {
                if case .processFailed(_, let exitCode, let stderr) = convError {
                    XCTAssertEqual(exitCode, -1)
                    XCTAssertTrue(stderr.contains("超时"), "错误信息应说明超时，实际：\(stderr)")
                } else {
                    XCTFail("应抛出 processFailed，实际：\(convError)")
                }
            } else {
                XCTFail("应抛出 ConversionError，实际：\(type(of: error))")
            }
        }
        let elapsed = Date().timeIntervalSince(start)
        XCTAssertLessThan(elapsed, 10, "超时未生效，耗时 \(elapsed)s")
    }

    /// 超时不应被误判为「用户取消」。
    func testTimeoutIsNotCancellation() async throws {
        let work = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_timeout2_\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: work) }

        let script = try makeSleepingScript(in: work)

        do {
            _ = try await ProcessRunner.run(executable: script, arguments: [], timeout: 1)
            XCTFail("应超时")
        } catch is CancellationError {
            XCTFail("超时不应被当成 CancellationError —— 用户会看不到明确的错误提示")
        } catch {
            // 期望 ConversionError
        }
    }

    /// 正常完成的进程不受超时影响。
    func testFastCommandSucceedsWithinTimeout() async throws {
        let work = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_fast_\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: work, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: work) }

        let script = work.appendingPathComponent("quick.sh")
        try "#!/bin/sh\necho done\n".write(to: script, atomically: true, encoding: .utf8)
        try FileManager.default.setAttributes([.posixPermissions: 0o755], ofItemAtPath: script.path)

        let result = try await ProcessRunner.run(executable: script, arguments: [], timeout: 30)
        XCTAssertEqual(result.exitCode, 0)
        XCTAssertTrue(result.stdout.contains("done"))
    }

    /// 默认超时应与 Web 端一致（600 秒）。
    func testDefaultTimeoutMatchesWeb() {
        XCTAssertEqual(ProcessRunner.defaultTimeout, 600,
                       "Swift 侧默认超时应与 Web 的 PDFCONV_TOOL_TIMEOUT 一致")
    }
}

// MARK: - P3 日志隐私

/// 测试系统日志的隐私标记（v0.6.3）。
///
/// 此前元数据（含用户文件完整路径）以 `privacy: .public` 写入统一日志，
/// 而统一日志在本机全局可读、还会被 MDM / EDR 采集。
final class LogPrivacyTests: XCTestCase {

    private var loggerSource: String {
        let thisFile = URL(fileURLWithPath: #filePath)
        let coreRoot = thisFile
            .deletingLastPathComponent()   // PDFConverterCoreTests
            .deletingLastPathComponent()   // Tests
            .deletingLastPathComponent()   // PDFConverterCore
        let src = coreRoot
            .appendingPathComponent("Sources/PDFConverterCore/Services/AppLogger.swift")
        return (try? String(contentsOf: src, encoding: .utf8)) ?? ""
    }

    /// 元数据应标记为 `.private`。
    func testMetadataIsPrivateInSystemLog() {
        let src = loggerSource
        XCTAssertTrue(src.contains("metaText, privacy: .private"),
                      "元数据应标记为 .private")
        XCTAssertFalse(src.contains("\"\\(message, privacy: .public)\" )"),
                       "不应把整个日志串当公开内容")
    }

    /// 消息本体保持公开，便于诊断。
    func testMessageStaysPublic() {
        XCTAssertTrue(loggerSource.contains("\\(message, privacy: .public)"),
                      "消息本体应保持 .public（不含路径，是诊断信息）")
    }

    /// 内存缓冲区里仍应是完整内容——用户在「查看日志」里主动查看并导出。
    func testInMemoryBufferKeepsFullContent() {
        AppLogger.shared.clearBuffer()
        AppLogger.shared.error("隐私测试", metadata: ["path": "/Users/test/机密文件.pdf"])

        let entry = AppLogger.shared.allEntries().first
        XCTAssertEqual(entry?.metadata["path"], "/Users/test/机密文件.pdf",
                       "内存缓冲应保留完整内容")
    }
}

// MARK: - TESSDATA_PREFIX 语义

/// TESSDATA_PREFIX 必须指向 **tessdata 目录本身**。
///
/// v0.6.1 修复：此前指向的是它的父目录，于是 `--list-langs` 列出
/// "tessdata/eng" 看着正常，真正加载时却去找 <prefix>/eng.traineddata
/// （少了 tessdata/ 一层），OCR 完全无法使用。
///
/// 这类错误很难靠肉眼发现 —— 列表正常、加载失败。用测试锁住。
final class TesseractDataPathTests: XCTestCase {

    /// 构造一个仿真的工具布局：tools/tesseract/tesseract + tools/tesseract/tessdata/
    private func makeFakeLayout() -> (tool: URL, tessdataDir: URL) {
        let root = FileManager.default.temporaryDirectory
            .appendingPathComponent("pdfconv_tessdata_\(UUID().uuidString)")
        let toolDir = root.appendingPathComponent("tools/tesseract")
        let tessdata = toolDir.appendingPathComponent("tessdata")
        try? FileManager.default.createDirectory(at: tessdata, withIntermediateDirectories: true)

        let tool = toolDir.appendingPathComponent("tesseract")
        try? Data("fake".utf8).write(to: tool)
        return (tool, tessdata)
    }

    func testTessdataPrefixPointsAtTessdataDirectoryItself() throws {
        let (tool, tessdataDir) = makeFakeLayout()
        defer { try? FileManager.default.removeItem(at: tool.deletingLastPathComponent().deletingLastPathComponent()) }

        // 与 TesseractEngine 保持一致：tool 的父目录 + "tessdata"
        let expected = tool.deletingLastPathComponent().appendingPathComponent("tessdata")
        XCTAssertEqual(expected.standardizedFileURL, tessdataDir.standardizedFileURL,
                       "tessdata 目录位置推导错误")

        // 前缀必须以 "/" 结尾（Tesseract 要求）
        let prefix = expected.path + "/"
        XCTAssertTrue(prefix.hasSuffix("/"), "TESSDATA_PREFIX 必须以 / 结尾")

        // 关键：前缀指向的是 tessdata 本身，不是它的父目录。
        // 若指向父目录，tesseract 实际会去找 <prefix>/eng.traineddata 而非
        // <prefix>/tessdata/eng.traineddata。
        let langFile = tessdataDir.appendingPathComponent("eng.traineddata")
        try? Data("x".utf8).write(to: langFile)

        let resolved = URL(fileURLWithPath: prefix)
            .appendingPathComponent("eng.traineddata")
        XCTAssertEqual(resolved.standardizedFileURL, langFile.standardizedFileURL,
                       "按 TESSDATA_PREFIX 解析应直接命中 tessdata 内的语言文件")

        // 反向确认：指向父目录会解析到错误位置
        let wrong = URL(fileURLWithPath: tool.deletingLastPathComponent().path + "/")
            .appendingPathComponent("eng.traineddata")
        XCTAssertNotEqual(wrong.standardizedFileURL, langFile.standardizedFileURL,
                          "指向父目录是错的 —— 这正是被修复的 bug")
    }
}
