"""产物缩略图 API 测试（P0-2 Web 端预览）。

缩略图让用户不必下载文件就能确认产物长什么样——
此前 Web 版只能下载后自己打开查看，是很明显的体验缺口。
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

try:
    import pymupdf as fitz
except ImportError:
    import fitz


class TestOutputPreview:
    """GET /api/jobs/{id}/files/{name}/preview"""

    @pytest.fixture(autouse=True)
    def fake_engine(self, monkeypatch):
        """用假引擎产出一份真实的多页 PDF（缩略图需要真 PDF 才能渲染）。"""

        async def fake_engine(ctx):
            out = ctx.output("input", "", "pdf")
            doc = fitz.open()
            for i in range(3):
                page = doc.new_page(width=200, height=200)
                page.insert_text((20, 40), f"page-{i}", fontsize=12)
            doc.save(str(out))
            doc.close()
            return [out]

        from app import orchestrator as orchestrator_module
        monkeypatch.setitem(orchestrator_module.ENGINES, "compressPDF", fake_engine)

    def _completed_job(self, client, tmp_path):
        src = tmp_path / "in.pdf"
        src.write_bytes(b"%PDF-1.4 fake")
        resp = client.post(
            "/api/jobs",
            data={"type": "compressPDF", "params": "{}"},
            files={"files": ("in.pdf", src.read_bytes(), "application/pdf")},
        )
        assert resp.status_code == 200, resp.text
        job_id = resp.json()["id"]
        for _ in range(50):
            job = client.get(f"/api/jobs/{job_id}").json()
            if job["status"] in ("completed", "failed", "cancelled"):
                break
        assert job["status"] == "completed", job
        return job_id, job["outputs"][0]["name"]

    def test_returns_png(self, client, tmp_path):
        job_id, name = self._completed_job(client, tmp_path)
        resp = client.get(f"/api/jobs/{job_id}/files/{name}/preview")
        assert resp.status_code == 200, resp.text
        assert resp.headers["content-type"] == "image/png"
        assert resp.content[:8] == b"\x89PNG\r\n\x1a\n", "应返回合法的 PNG"

    def test_page_parameter_selects_page(self, client, tmp_path):
        job_id, name = self._completed_job(client, tmp_path)
        for page in (1, 2, 3):
            resp = client.get(f"/api/jobs/{job_id}/files/{name}/preview?page={page}")
            assert resp.status_code == 200

    def test_page_out_of_range_404(self, client, tmp_path):
        job_id, name = self._completed_job(client, tmp_path)
        resp = client.get(f"/api/jobs/{job_id}/files/{name}/preview?page=99")
        assert resp.status_code == 404

    def test_unknown_output_404(self, client, tmp_path):
        job_id, _ = self._completed_job(client, tmp_path)
        resp = client.get(f"/api/jobs/{job_id}/files/不存在.pdf/preview")
        assert resp.status_code == 404

    def test_requires_token_when_enabled(self, client, tmp_path, monkeypatch):
        """开启访问令牌后，预览接口同样受保护。"""
        from app import main as main_module

        job_id, name = self._completed_job(client, tmp_path)
        monkeypatch.setattr(main_module, "ACCESS_TOKEN", "secret-token")
        resp = client.get(f"/api/jobs/{job_id}/files/{name}/preview")
        assert resp.status_code == 401
