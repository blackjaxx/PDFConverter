"""P1-2 回归测试：合并 PDF 的输入顺序必须稳定。

v0.6.2 修复：Web 端此前用 `iterdir()` 取输入文件，顺序由文件系统目录项
顺序决定，**不保证与上传顺序一致**——合并 PDF 的页序因此在不同机器 /
不同文件系统上可能不同。

现在改用 `job.input_names`（上传时的有序列表）按序取文件。
"""
import asyncio
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import orchestrator as orchestrator_module  # noqa: E402
from app.orchestrator import Orchestrator  # noqa: E402

class TestMergeInputOrder:
    """验证 _process 取输入文件时用的是上传顺序，而非文件系统顺序。"""

    @pytest.mark.asyncio
    async def test_inputs_follow_upload_order(self, tmp_path, monkeypatch):
        """构造「文件系统顺序与上传顺序相反」的场景，验证取到的顺序正确。"""
        orch = Orchestrator()
        # 直接控制 _ensure_job_dir 的返回，避免依赖全局 OUTPUT_DIR
        job_dir = tmp_path / "job"
        (job_dir / "inputs").mkdir(parents=True)
        monkeypatch.setattr(orch, "_ensure_job_dir", lambda job_id: job_dir)

        # 创建文件，命名故意让字典序与上传顺序相反
        names = ["zebra.pdf", "apple.pdf", "mango.pdf"]
        for n in names:
            (job_dir / "inputs" / n).write_bytes(b"%PDF-1.4 fake")

        captured: list[list[str]] = []

        async def fake_engine(ctx):
            captured.append([p.name for p in ctx.inputs])
            return []

        monkeypatch.setitem(orchestrator_module.ENGINES, "mergePDF", fake_engine)

        # 上传顺序：zebra → apple → mango（故意不是字典序）
        job = orch.enqueue("mergePDF", "合并 PDF", names, {}, [], job_id="j1")

        # 直接跑一次 _process（跳过 worker）
        await orch._process(job)

        assert captured, "引擎未被调用"
        assert captured[0] == names, (
            f"输入顺序应与上传顺序一致 {names}，实际 {captured[0]}"
        )

    @pytest.mark.asyncio
    async def test_missing_input_is_skipped_not_crashing(self, tmp_path, monkeypatch):
        """某个输入文件缺失时应跳过，而不是让整个任务崩溃。"""
        orch = Orchestrator()
        job_dir = tmp_path / "job"
        (job_dir / "inputs").mkdir(parents=True)
        monkeypatch.setattr(orch, "_ensure_job_dir", lambda job_id: job_dir)

        (job_dir / "inputs" / "present.pdf").write_bytes(b"%PDF-1.4 fake")

        captured: list[list[str]] = []

        async def fake_engine(ctx):
            captured.append([p.name for p in ctx.inputs])
            return []

        monkeypatch.setitem(orchestrator_module.ENGINES, "mergePDF", fake_engine)

        job = orch.enqueue("mergePDF", "合并 PDF",
                           ["present.pdf", "gone.pdf"], {}, [], job_id="j2")
        await orch._process(job)

        assert captured[0] == ["present.pdf"], (
            f"应只取存在的文件，实际 {captured[0]}"
        )


class TestRetryPreservesOrder:
    """retry 应保持原有输入顺序。"""

    @pytest.mark.asyncio
    async def test_retry_keeps_input_order(self, tmp_path, monkeypatch):
        orch = Orchestrator()
        job_dir = tmp_path / "job"
        (job_dir / "inputs").mkdir(parents=True)

        # retry 会创建**新**任务目录，按 job_id 区分
        def _ensure(job_id: str):
            d = tmp_path / job_id
            (d / "inputs").mkdir(parents=True, exist_ok=True)
            return d

        monkeypatch.setattr(orch, "_ensure_job_dir", _ensure)
        # retry 从旧任务目录读输入
        monkeypatch.setattr(orch, "_job_dir", lambda job_id: job_dir)

        names = ["zebra.pdf", "apple.pdf"]
        for n in names:
            (job_dir / "inputs" / n).write_bytes(b"%PDF-1.4 fake")

        orch.jobs["orig"] = orchestrator_module.Job(
            id="orig", type="mergePDF", display="合并 PDF",
            input_names=list(names), params={},
        )

        new_job = orch.retry("orig")
        assert new_job is not None
        assert new_job.input_names == names, (
            f"重试应保持输入顺序 {names}，实际 {new_job.input_names}"
        )
