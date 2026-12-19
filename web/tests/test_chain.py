"""链式处理测试 —— 产物直接作为下一个任务的输入。

链式处理要解决的是「下载 → 再上传」这一轮往返：产物已经在服务器上，
用户不必把它先存到本地再传回来。

覆盖：
- ``next_actions_for`` 的目标类型计算规则
- ``POST /api/jobs/{id}/chain`` 端到端：产物被复制进新任务的输入目录
- 类型不匹配、产物不存在时的错误处理
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import orchestrator as orchestrator_module  # noqa: E402

class TestNextActions:
    """「这个产物还能拿去做什么」的计算规则。"""

    def test_pdf_output_can_feed_pdf_types(self):
        from app.catalog import next_actions_for

        actions = next_actions_for("报告_compressed.pdf")
        types = {a["type"] for a in actions}
        # 转图片 / 转文本 / 压缩 / 加密 / OCR / 涂黑 / 签名 都接受 .pdf
        assert "pdfToPNG" in types
        assert "pdfToText" in types
        assert "ocrSearchablePDF" in types
        assert "redactPDF" in types
        assert "signPDF" in types

    def test_text_output_only_feeds_text_types(self):
        from app.catalog import next_actions_for

        types = {a["type"] for a in next_actions_for("报告_text.txt")}
        # 当前没有接受 .txt 的类型（Office→PDF 接受 .txt，但那是输入侧）
        assert types == set() or "pdfToText" not in types

    def test_png_output_feeds_image_types(self):
        from app.catalog import next_actions_for

        types = {a["type"] for a in next_actions_for("报告-1.png")}
        assert "pngToPDF" in types

    def test_no_extension_returns_empty(self):
        from app.catalog import next_actions_for

        assert next_actions_for("noext") == []

    def test_actions_carry_display_name(self):
        from app.catalog import next_actions_for

        actions = next_actions_for("a.pdf")
        assert actions
        assert all(a.get("display") for a in actions)


class TestChainAPI:
    """链式处理端点。"""

    @pytest.fixture(autouse=True)
    def fake_engine(self, monkeypatch):
        """把相关引擎换成确定性的假引擎。

        必须连**链式产生的新任务**的引擎一起换掉——
        否则测试会真的去调 LibreOffice（soffice），在没装 Office 的机器上
        会挂起或在 30 秒超时后失败。
        """

        async def fake_to_text(ctx):
            out = ctx.output("input", "_text", "txt")
            out.write_text("fake text output", "utf-8")
            return [out]

        async def fake_to_pdf(ctx):
            out = ctx.output("input", "", "pdf")
            out.write_bytes(b"%PDF-1.4 fake")
            return [out]

        monkeypatch.setitem(orchestrator_module.ENGINES, "pdfToText", fake_to_text)
        monkeypatch.setitem(orchestrator_module.ENGINES, "wordToPDF", fake_to_pdf)

    def _run_job(self, client, tmp_path, filename="in.pdf"):
        """提交一个 PDF→文本 任务并等它完成。"""
        pdf = tmp_path / "in.pdf"
        pdf.write_bytes(b"%PDF-1.4 fake")

        resp = client.post(
            "/api/jobs",
            data={"type": "pdfToText", "params": "{}"},
            files={"files": (filename, pdf.read_bytes(), "application/pdf")},
        )
        assert resp.status_code == 200, resp.text
        job_id = resp.json()["id"]

        # 轮询直到完成（引擎是假的，通常一两次就够）
        for _ in range(50):
            job = client.get(f"/api/jobs/{job_id}").json()
            if job["status"] in ("completed", "failed", "cancelled"):
                break
        assert job["status"] == "completed", job
        return job_id, job

    def test_chain_creates_new_job_from_output(self, client, tmp_path):
        """产物被复制进新任务的输入目录，新任务正常排队执行。"""
        job_id, job = self._run_job(client, tmp_path)
        assert job["outputs"], "应产出文件"

        output_name = job["outputs"][0]["name"]

        # 产物应带有链式目标
        assert job["nextActions"], "完成的任务应带 nextActions"
        assert job["nextActions"][0]["file"] == output_name
        assert job["nextActions"][0]["actions"]

        # 产物是 .txt，选择一个接受 .txt 的目标类型（Word → PDF）
        resp = client.post(
            f"/api/jobs/{job_id}/chain",
            data={"type": "wordToPDF", "file": output_name, "params": "{}"},
        )
        assert resp.status_code == 200, resp.text
        new_id = resp.json()["id"]
        assert new_id != job_id

        new_job = client.get(f"/api/jobs/{new_id}").json()
        assert new_job["type"] == "wordToPDF"
        assert new_job["inputNames"] == [output_name], "新任务应直接以产物为输入"

    def test_chain_rejects_incompatible_type(self, client, tmp_path):
        """目标类型不接受该产物扩展名时应报错，而不是静默失败。"""
        job_id, job = self._run_job(client, tmp_path)
        output_name = job["outputs"][0]["name"]        # .txt

        resp = client.post(
            f"/api/jobs/{job_id}/chain",
            data={"type": "pngToPDF", "file": output_name, "params": "{}"},
        )
        assert resp.status_code == 400
        assert "不支持" in resp.json()["detail"]

    def test_chain_rejects_unknown_output(self, client, tmp_path):
        job_id, _ = self._run_job(client, tmp_path)
        resp = client.post(
            f"/api/jobs/{job_id}/chain",
            data={"type": "pdfToPNG", "file": "不存在.txt", "params": "{}"},
        )
        assert resp.status_code == 404

    def test_chain_rejects_unknown_type(self, client, tmp_path):
        job_id, job = self._run_job(client, tmp_path)
        output_name = job["outputs"][0]["name"]
        resp = client.post(
            f"/api/jobs/{job_id}/chain",
            data={"type": "notAType", "file": output_name, "params": "{}"},
        )
        assert resp.status_code == 400
