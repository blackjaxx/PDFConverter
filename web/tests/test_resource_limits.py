"""资源回收测试：任务 TTL 清理与磁盘配额（P1-5）。

v0.6.3 新增：此前任务与产物只增不减，`data/outputs/` 无限膨胀，
长跑服务最终写满磁盘。现在引入 TTL 清理与磁盘配额两道闸门。
"""
import asyncio
import os
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import orchestrator as orchestrator_module  # noqa: E402
from app.orchestrator import Orchestrator  # noqa: E402

class TestJobTTL:
    """任务 TTL：超过保留时长的已结束任务应被自动清理。"""

    def test_expired_jobs_are_cleaned(self, tmp_path, monkeypatch):
        orch = Orchestrator()
        monkeypatch.setattr(orchestrator_module, "OUTPUT_DIR", tmp_path)

        # 一个很久以前完成的旧任务
        old = orchestrator_module.Job(
            id="old", type="pdfToText", display="PDF → 文本",
            input_names=[], params={},
            created_at=time.time() - 48 * 3600,   # 48 小时前
            status="completed",
        )
        # 一个刚刚完成的新任务
        new = orchestrator_module.Job(
            id="new", type="pdfToText", display="PDF → 文本",
            input_names=[], params={},
            created_at=time.time(),
            status="completed",
        )
        orch.jobs["old"] = old
        orch.jobs["new"] = new

        # TTL 设为 24 小时
        monkeypatch.setattr(orchestrator_module, "JOB_TTL_HOURS", 24)

        removed = orch.cleanup_expired()

        assert removed == 1, f"应只清理 1 个过期任务，实际 {removed}"
        assert "old" not in orch.jobs, "过期任务应被移除"
        assert "new" in orch.jobs, "未过期任务应保留"

    def test_running_jobs_are_not_cleaned(self, tmp_path, monkeypatch):
        """运行中的任务不能被 TTL 清理掉。"""
        orch = Orchestrator()
        monkeypatch.setattr(orchestrator_module, "OUTPUT_DIR", tmp_path)
        monkeypatch.setattr(orchestrator_module, "JOB_TTL_HOURS", 24)

        running = orchestrator_module.Job(
            id="running", type="pdfToText", display="PDF → 文本",
            input_names=[], params={},
            created_at=time.time() - 48 * 3600,
            status="running",
        )
        orch.jobs["running"] = running

        removed = orch.cleanup_expired()

        assert removed == 0, "运行中的任务不应被清理"
        assert "running" in orch.jobs

    def test_ttl_disabled_keeps_everything(self, tmp_path, monkeypatch):
        """TTL 设为 0 时不清理任何任务。"""
        orch = Orchestrator()
        monkeypatch.setattr(orchestrator_module, "OUTPUT_DIR", tmp_path)
        monkeypatch.setattr(orchestrator_module, "JOB_TTL_HOURS", 0)

        old = orchestrator_module.Job(
            id="old", type="pdfToText", display="PDF → 文本",
            input_names=[], params={},
            created_at=time.time() - 999 * 3600,
            status="completed",
        )
        orch.jobs["old"] = old

        assert orch.cleanup_expired() == 0
        assert "old" in orch.jobs

    def test_cleanup_removes_disk_files(self, tmp_path, monkeypatch):
        """清理任务时，其磁盘目录也应被删除。"""
        orch = Orchestrator()
        monkeypatch.setattr(orchestrator_module, "OUTPUT_DIR", tmp_path)
        monkeypatch.setattr(orchestrator_module, "JOB_TTL_HOURS", 24)

        job_dir = tmp_path / "old"
        (job_dir / "inputs").mkdir(parents=True)
        (job_dir / "inputs" / "a.pdf").write_bytes(b"x" * 100)

        old = orchestrator_module.Job(
            id="old", type="pdfToText", display="PDF → 文本",
            input_names=["a.pdf"], params={},
            created_at=time.time() - 48 * 3600,
            status="completed",
        )
        orch.jobs["old"] = old

        orch.cleanup_expired()

        assert not job_dir.exists(), "过期任务的磁盘目录应被删除"


class TestDiskQuota:
    """磁盘配额：超过阈值时拒绝新任务。"""

    def test_disk_usage_is_measured(self, tmp_path, monkeypatch):
        orch = Orchestrator()
        monkeypatch.setattr(orchestrator_module, "OUTPUT_DIR", tmp_path)

        (tmp_path / "a.bin").write_bytes(b"x" * 1000)
        (tmp_path / "sub").mkdir()
        (tmp_path / "sub" / "b.bin").write_bytes(b"y" * 2000)

        assert orch.disk_usage_bytes() == 3000

    def test_quota_not_exceeded_when_under_limit(self, tmp_path, monkeypatch):
        orch = Orchestrator()
        monkeypatch.setattr(orchestrator_module, "OUTPUT_DIR", tmp_path)
        (tmp_path / "a.bin").write_bytes(b"x" * 1000)

        # 配额 1GB，远大于实际占用
        monkeypatch.setattr(orchestrator_module, "MAX_DISK_GB", 1)
        assert orch.disk_quota_exceeded() is False

    def test_quota_exceeded_when_over_limit(self, tmp_path, monkeypatch):
        orch = Orchestrator()
        monkeypatch.setattr(orchestrator_module, "OUTPUT_DIR", tmp_path)

        # 配额设为 0 GB 会被视为「不限制」，这里用极小的阈值模拟：
        # 直接改 MAX_DISK_GB 为 0 并单独测 disk_usage_bytes 的判定逻辑
        monkeypatch.setattr(orchestrator_module, "MAX_DISK_GB", 1)
        # 造一个超过 1GB 的稀疏文件（不实际占用磁盘）
        big = tmp_path / "big.bin"
        with open(big, "wb") as f:
            f.truncate(2 * 1024 * 1024 * 1024)  # 2GB 稀疏文件

        assert orch.disk_quota_exceeded() is True

    def test_quota_disabled_when_zero(self, tmp_path, monkeypatch):
        """配额为 0 表示不限制。"""
        orch = Orchestrator()
        monkeypatch.setattr(orchestrator_module, "OUTPUT_DIR", tmp_path)
        monkeypatch.setattr(orchestrator_module, "MAX_DISK_GB", 0)

        big = tmp_path / "big.bin"
        with open(big, "wb") as f:
            f.truncate(2 * 1024 * 1024 * 1024)

        assert orch.disk_quota_exceeded() is False


class TestQuotaAPI:
    """API 层：超配额时返回 507。"""

    def test_create_job_rejected_when_quota_exceeded(self, client, monkeypatch):
        monkeypatch.setattr(orchestrator_module.orchestrator, "disk_quota_exceeded", lambda: True)
        monkeypatch.setattr(orchestrator_module.orchestrator, "disk_usage_bytes", lambda: 6 * 1024 ** 3)

        resp = client.post(
            "/api/jobs",
            data={"type": "pdfToText", "params": "{}"},
            files={"files": ("a.pdf", b"%PDF-1.4", "application/pdf")},
        )
        assert resp.status_code == 507, f"超配额应返回 507，实际 {resp.status_code}"
        assert "存储空间不足" in resp.json()["detail"]

    def test_storage_status_endpoint(self, client):
        resp = client.get("/api/storage")
        assert resp.status_code == 200
        data = resp.json()
        assert "usedBytes" in data
        assert "quotaGB" in data
        assert "exceeded" in data
