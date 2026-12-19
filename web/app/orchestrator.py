"""任务调度 —— 桌面版 JobOrchestrator（Swift actor）的 asyncio 移植。

行为对齐：
- 队列 + 并发上限（maxConcurrent，默认 2）
- pending / running / completed / failed / cancelled 状态机
- 取消：pending 直接移除；running 通过 Task.cancel() 中断
- 状态广播：对应 broadcastUpdate，这里推给 SSE 订阅者
- 任务目录：桌面版是 $TMPDIR/PDFConverter/<uuid>，这里是 data/outputs/<uuid>
"""
import asyncio
import json
import shutil
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path

from .catalog import next_actions_for
from .config import CLEANUP_INTERVAL_SECONDS, JOB_TTL_HOURS, MAX_CONCURRENT, MAX_DISK_GB, OUTPUT_DIR
from .engines import ENGINES, JobContext
from .tools import ConversionError, ToolMissing

@dataclass
class Job:
    id: str
    type: str
    display: str
    input_names: list[str]
    params: dict
    created_at: float = field(default_factory=time.time)
    status: str = "pending"       # pending/running/completed/failed/cancelled
    progress: float = 0.0
    outputs: list[dict] = field(default_factory=list)  # [{name, size}]
    # 链式处理：产物还能拿去做什么（[{type, display}]），完成后计算
    next_actions: list[dict] = field(default_factory=list)
    error: str | None = None
    details: str | None = None
    error_tool: str | None = None   # 缺失的 CLI 工具名（结构化，前端无需解析文案）
    # 任务归属：签发该任务的令牌哈希（空串 = 匿名部署下的公共任务）
    owner: str = ""
    task: asyncio.Task | None = field(default=None, repr=False)

    def to_json(self) -> dict:
        return {
            "id": self.id,
            "type": self.type,
            "display": self.display,
            "inputNames": self.input_names,
            "owner": self.owner,
            "status": self.status,
            "progress": round(self.progress, 3),
            "outputs": self.outputs,
            "nextActions": self.next_actions,
            "error": self.error,
            "errorTool": self.error_tool,
            "details": self.details,
            "createdAt": self.created_at,
        }


class Orchestrator:
    def __init__(self):
        self.jobs: dict[str, Job] = {}
        self.queue: asyncio.Queue[str] = asyncio.Queue()
        self.subscribers: dict[asyncio.Queue, object] = {}
        self._workers: list[asyncio.Task] = []
        self._cleanup_task: asyncio.Task | None = None

    # ── 启动 / 停止 ──

    def start(self):
        for i in range(MAX_CONCURRENT):
            self._workers.append(asyncio.create_task(self._worker(i)))
        # v0.6.3：启动定期清理协程，回收过期任务与磁盘空间
        self._cleanup_task = asyncio.create_task(self._cleanup_loop())

    async def stop(self):
        if self._cleanup_task:
            self._cleanup_task.cancel()
        for w in self._workers:
            w.cancel()
        await asyncio.gather(*self._workers, return_exceptions=True)

    # ── SSE 订阅 ──

    def subscribe(self, identity=None) -> asyncio.Queue:
        """订阅任务更新。

        `identity` 决定这个订阅者能看到谁的任务——
        多用户部署下不能把 A 的任务推给 B。
        """
        q: asyncio.Queue = asyncio.Queue(maxsize=64)
        self.subscribers[q] = identity
        return q

    def unsubscribe(self, q: asyncio.Queue):
        self.subscribers.pop(q, None)

    def broadcast(self):
        # 每个订阅者按自己的身份单独生成快照
        for q, ident in list(self.subscribers.items()):
            try:
                owner = getattr(ident, "token_hash", "") or None
                is_admin = bool(getattr(ident, "is_admin", False))
                payload = json.dumps(self.snapshot(owner, is_admin), ensure_ascii=False)
                q.put_nowait(payload)
            except asyncio.QueueFull:
                pass

    def snapshot(self, owner: str | None = None, is_admin: bool = False) -> list[dict]:
        """任务快照。普通用户只看得到自己的任务，管理员看得到全部。"""
        items = sorted(self.jobs.values(), key=lambda j: j.created_at, reverse=True)
        if not is_admin and owner is not None:
            items = [j for j in items if j.owner == owner]
        return [j.to_json() for j in items]

    # ── 任务操作 ──

    def enqueue(self, type_key: str, display: str, input_names: list[str],
                params: dict, input_paths: list[Path],
                job_id: str | None = None, owner: str = "") -> Job:
        """job_id：调用方已按此 ID 建好目录并存好输入文件时必须传入，
        否则 worker 会去一个空目录找输入（对齐 bug 教训）。"""
        job = Job(id=job_id or uuid.uuid4().hex, type=type_key, display=display,
                  input_names=input_names, params=params, owner=owner)
        self.jobs[job.id] = job
        self.queue.put_nowait(job.id)
        self.broadcast()
        return job

    def cancel(self, job_id: str):
        job = self.jobs.get(job_id)
        if not job:
            return
        if job.status == "pending":
            job.status = "cancelled"
            self.broadcast()
        elif job.status == "running" and job.task:
            job.task.cancel()

    def remove(self, job_id: str):
        """移除任务并删除其磁盘文件。

        v0.6.3 修复：此前对**运行中**的任务，先 `task.cancel()`（异步生效）
        紧接着 `shutil.rmtree` 删目录——子进程可能还在往已删除的目录里写文件，
        产生 ENOENT 错误；且 `_process` 的 finally 还会 broadcast 一个
        已被移除的任务。

        现在：运行中的任务先取消并等待其真正退出，再删目录。
        """
        job = self.jobs.get(job_id)
        if not job:
            return

        if job.status == "running" and job.task and not job.task.done():
            job.task.cancel()
            # 延迟删除目录：等子进程真正退出后再清盘
            asyncio.get_event_loop().create_task(self._remove_after_exit(job))
            self.jobs.pop(job_id, None)
            self.broadcast()
            return

        self.jobs.pop(job_id, None)
        shutil.rmtree(self._job_dir(job.id), ignore_errors=True)
        self.broadcast()

    async def _remove_after_exit(self, job: Job):
        """等待任务退出后再删除其磁盘目录。"""
        try:
            await asyncio.wait_for(asyncio.shield(job.task), timeout=10)
        except (asyncio.TimeoutError, asyncio.CancelledError):
            pass
        except Exception:
            pass
        finally:
            shutil.rmtree(self._job_dir(job.id), ignore_errors=True)

    def clear_completed(self, owner: str | None = None, is_admin: bool = False) -> int:
        targets = [j.id for j in self.jobs.values()
                   if j.status in ("completed", "failed", "cancelled")
                   and (is_admin or owner is None or j.owner == owner)]
        for jid in targets:
            self.remove(jid)
        return len(targets)

    def clear_all(self, owner: str | None = None, is_admin: bool = False) -> int:
        if is_admin or owner is None:
            targets = list(self.jobs)
        else:
            targets = [jid for jid, j in self.jobs.items() if j.owner == owner]
        for jid in targets:
            self.remove(jid)
        return len(targets)

    def retry(self, job_id: str) -> Job | None:
        """对应 retryJob：以原参数重新入队一份新任务（输入文件从旧任务目录拷贝）。"""
        old = self.jobs.get(job_id)
        if not old:
            return None
        old_dir = self._job_dir(job_id) / "inputs"
        new_dir = self._ensure_job_dir(uuid.uuid4().hex) / "inputs"
        paths = []
        for name in old.input_names:
            src = old_dir / name
            if src.exists():
                dst = new_dir / name
                shutil.copy2(src, dst)
                paths.append(dst)
        job = self.enqueue(old.type, old.display, list(old.input_names),
                           dict(old.params), paths, owner=old.owner)
        return job

    def job_output_file(self, job_id: str, name: str) -> Path | None:
        """下载定位：只允许访问已登记的输出文件（防目录穿越）。"""
        job = self.jobs.get(job_id)
        if not job or job.status != "completed":
            return None
        if name not in [o["name"] for o in job.outputs]:
            return None
        path = self._job_dir(job_id) / "out" / name
        return path if path.exists() else None

    # ── 内部 ──

    @staticmethod
    def _job_dir(job_id: str) -> Path:
        """任务目录路径（**不创建**目录）。"""
        return OUTPUT_DIR / job_id

    @staticmethod
    def _ensure_job_dir(job_id: str) -> Path:
        """任务目录路径，并确保目录存在（上传 / 执行时用）。"""
        d = OUTPUT_DIR / job_id
        (d / "inputs").mkdir(parents=True, exist_ok=True)
        return d

    async def _worker(self, index: int):
        while True:
            job_id = await self.queue.get()
            job = self.jobs.get(job_id)
            if not job or job.status != "pending":
                continue  # 已被取消/移除
            # 外层保险层：调度器自身的任何意外都不允许杀死 worker
            # （一旦 worker 退出，其后所有任务都会永久卡在 pending）
            try:
                await self._process(job)
            except asyncio.CancelledError:
                job.status = "cancelled"
                self.broadcast()
            except Exception as e:
                job.status, job.error = "failed", f"调度器内部错误: {type(e).__name__}"
                job.details = str(e)
                self.broadcast()
            finally:
                job.task = None

    async def _process(self, job: Job):
        job.status = "running"
        job.progress = 0.05
        job.task = asyncio.current_task()
        self.broadcast()

        job_dir = self._ensure_job_dir(job.id)
        # v0.6.2 修复：此前用 `iterdir()` 取输入文件，顺序由文件系统目录项
        # 顺序决定，**不保证与上传顺序一致**——合并 PDF 的页序因此在不同
        # 机器 / 不同文件系统上可能不同。`job.input_names` 是上传时的有序
        # 列表，直接按它取文件即可保证顺序稳定。
        inputs_dir = job_dir / "inputs"
        inputs = []
        for name in job.input_names:
            p = inputs_dir / name
            if p.is_file():
                inputs.append(p)

        async def progress(value: float):
            job.progress = max(job.progress, min(1.0, value))
            self.broadcast()

        ctx = JobContext(job_id=job.id, type=job.type, inputs=inputs,
                         work_dir=job_dir, params=dict(job.params),
                         progress=progress)

        try:
            engine = ENGINES[job.type]
            outputs = await engine(ctx)
            job.outputs = [{"name": p.name, "size": p.stat().st_size} for p in outputs]
            # 链式处理：算出每个产物还能接着做哪些转换
            job.next_actions = []
            for item in job.outputs:
                actions = next_actions_for(item["name"])
                if actions:
                    job.next_actions.append({"file": item["name"], "actions": actions})
            job.status = "completed"
            job.progress = 1.0
        except (ConversionError, ToolMissing) as e:
            job.status, job.error = "failed", e.message
            job.details = getattr(e, "details", None)
            # 缺失工具时记录工具名（结构化），前端据此展示安装指引
            if isinstance(e, ToolMissing):
                job.error_tool = e.name
        except asyncio.CancelledError:
            job.status = "cancelled"
        except Exception as e:  # 未知异常兜底
            job.status, job.error = "failed", f"内部错误: {type(e).__name__}"
            job.details = str(e)
        finally:
            self.broadcast()

    # ── 资源回收（v0.6.3 新增）──

    async def _cleanup_loop(self):
        """定期清理过期任务，回收磁盘空间。

        v0.6.3 新增：此前任务与产物只增不减——`data/outputs/` 下的
        输入 / 输出 / 中间文件永不删除，长跑服务最终会写满磁盘。
        """
        while True:
            try:
                await asyncio.sleep(CLEANUP_INTERVAL_SECONDS)
                self.cleanup_expired()
            except asyncio.CancelledError:
                break
            except Exception:
                # 清理失败不应影响服务
                pass

    def cleanup_expired(self) -> int:
        """删除超过 TTL 的已结束任务及其磁盘文件，返回删除数量。"""
        if JOB_TTL_HOURS <= 0:
            return 0

        cutoff = time.time() - JOB_TTL_HOURS * 3600
        targets = [
            j.id for j in self.jobs.values()
            if j.status in ("completed", "failed", "cancelled") and j.created_at < cutoff
        ]
        for jid in targets:
            self.remove(jid)
        return len(targets)

    def disk_usage_bytes(self) -> int:
        """outputs 目录占用的总字节数。"""
        total = 0
        if not OUTPUT_DIR.exists():
            return 0
        for p in OUTPUT_DIR.rglob("*"):
            try:
                if p.is_file():
                    total += p.stat().st_size
            except OSError:
                continue
        return total

    def disk_quota_exceeded(self) -> bool:
        """磁盘占用是否超过配额。"""
        if MAX_DISK_GB <= 0:
            return False
        limit = MAX_DISK_GB * 1024 * 1024 * 1024
        return self.disk_usage_bytes() > limit


orchestrator = Orchestrator()
