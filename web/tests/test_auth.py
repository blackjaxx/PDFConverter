"""Web 版鉴权与生命周期测试（v0.6.3 加固）。

覆盖：
- 访问令牌用常量时间比较，且只接受 header（不再接受 ?token=）
- 未设置令牌时服务完全开放（保持向后兼容）
- 一次性下载票据：签发 → 下载 → 票据失效
- lifespan 取代已废弃的 on_event
"""
import sys
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import main as main_module  # noqa: E402

class TestTokenAuth:
    """访问令牌校验。"""

    def test_no_token_allows_access(self, client):
        """未设置令牌时保持开放（向后兼容）。"""
        resp = client.get("/api/types")
        assert resp.status_code == 200

    def test_token_required_when_configured(self, client, monkeypatch):
        """设置了令牌后，无令牌请求应被拒绝。"""
        monkeypatch.setattr(main_module, "ACCESS_TOKEN", "secret-token-123")

        resp = client.get("/api/types")
        assert resp.status_code == 401, f"无令牌应返回 401，实际 {resp.status_code}"

    def test_correct_token_accepted(self, client, monkeypatch):
        """正确的令牌应通过。"""
        monkeypatch.setattr(main_module, "ACCESS_TOKEN", "secret-token-123")

        resp = client.get("/api/types", headers={"X-Access-Token": "secret-token-123"})
        assert resp.status_code == 200

    def test_wrong_token_rejected(self, client, monkeypatch):
        """错误的令牌应被拒绝。"""
        monkeypatch.setattr(main_module, "ACCESS_TOKEN", "secret-token-123")

        resp = client.get("/api/types", headers={"X-Access-Token": "wrong-token"})
        assert resp.status_code == 401

    def test_query_param_token_no_longer_accepted(self, client, monkeypatch):
        """`?token=` 查询参数不再被接受。

        v0.6.3：URL 会被写进 access log、反向代理日志与浏览器历史，
        令牌不该出现在 URL 里。
        """
        monkeypatch.setattr(main_module, "ACCESS_TOKEN", "secret-token-123")

        resp = client.get("/api/types?token=secret-token-123")
        assert resp.status_code == 401, "?token= 参数应不再被接受"

    def test_missing_token_gives_clear_message(self, client, monkeypatch):
        """缺少令牌时应给出可操作的提示。"""
        monkeypatch.setattr(main_module, "ACCESS_TOKEN", "secret-token-123")

        resp = client.get("/api/types")
        assert resp.status_code == 401
        assert "X-Access-Token" in resp.json()["detail"], (
            f"错误提示应指明用哪个头，实际：{resp.json()['detail']}"
        )

    def test_uses_constant_time_comparison(self):
        """应使用 hmac.compare_digest 而非普通字符串比较。

        普通 `!=` 会在首个不匹配字符处提前返回，攻击者可据此逐字节试探。
        """
        src = (Path(__file__).resolve().parent.parent / "app" / "main.py").read_text("utf-8")
        assert "hmac.compare_digest" in src, "应使用 hmac.compare_digest"
        assert "token != ACCESS_TOKEN" not in src, "不应再用普通 != 比较令牌"


class TestDownloadTicket:
    """一次性下载票据。"""

    def test_ticket_flow(self, client, tmp_path, monkeypatch):
        """签发票据 → 用票据下载 → 票据不可复用。"""
        import app.main as mm

        # 造一个已完成任务 + 输出文件
        job_dir = tmp_path / "job"
        out_dir = job_dir / "out"
        out_dir.mkdir(parents=True)
        (job_dir / "inputs").mkdir(parents=True)
        target = out_dir / "报告.pdf"
        target.write_bytes(b"%PDF-1.4 test")

        job = mm.orchestrator.enqueue("pdfToText", "PDF → 文本", [], {}, [], job_id="tick")
        job.status = "completed"
        job.outputs = [{"name": "报告.pdf", "size": target.stat().st_size}]

        monkeypatch.setattr(mm.orchestrator, "job_output_file",
                            lambda jid, name: target if name == "报告.pdf" else None)

        # 签发票据
        resp = client.get("/api/jobs/tick/files/%E6%8A%A5%E5%91%8A.pdf/ticketed")
        assert resp.status_code == 200, resp.text
        ticket = resp.json()["ticket"]
        assert ticket

        # 用票据下载
        resp = client.get(f"/api/download/{ticket}")
        assert resp.status_code == 200
        assert resp.content == b"%PDF-1.4 test"

        # 票据一次性——再用应失效
        resp = client.get(f"/api/download/{ticket}")
        assert resp.status_code == 404, "票据应一次性失效"

    def test_invalid_ticket_rejected(self, client):
        """无效票据应返回 404。"""
        resp = client.get("/api/download/nonexistent-ticket")
        assert resp.status_code == 404


class TestLifespan:
    """lifespan 取代 on_event。"""

    def test_no_deprecated_on_event(self):
        """源码里不应再有 `@app.on_event`（FastAPI 已废弃）。

        只匹配真正的装饰器用法——文档字符串里提到 on_event 是正常的。
        装饰器一定出现在行首（前面只有缩进），而 docstring 里的引用
        通常在句子中间。
        """
        import re
        pattern = re.compile(r"^\s*@app\.on_event", re.MULTILINE)
        app_dir = Path(__file__).resolve().parent.parent / "app"
        for py in list(app_dir.glob("*.py")) + [app_dir.parent / "run.py"]:
            src = py.read_text("utf-8")
            assert not pattern.search(src), (
                f"{py.name} 仍使用已废弃的 @app.on_event"
            )

    def test_lifespan_starts_and_stops_orchestrator(self):
        """lifespan 应负责启动与停止编排器。"""
        src = (Path(__file__).resolve().parent.parent / "app" / "main.py").read_text("utf-8")
        assert "orchestrator.start()" in src
        assert "await orchestrator.stop()" in src


class TestSecurityHeaders:
    """安全响应头（CSP 等）。"""

    def test_security_headers_present(self, client):
        """响应应带上一组安全头。"""
        resp = client.get("/api/types")
        assert resp.headers.get("X-Content-Type-Options") == "nosniff"
        assert resp.headers.get("X-Frame-Options") == "DENY"
        assert resp.headers.get("Referrer-Policy") == "no-referrer"

    def test_csp_restricts_script_sources(self, client):
        """CSP 应限制脚本只能同源，挡住外部脚本注入。"""
        resp = client.get("/api/types")
        csp = resp.headers.get("Content-Security-Policy", "")
        assert "default-src 'self'" in csp, f"CSP 缺少 default-src：{csp}"
        assert "script-src 'self'" in csp, f"CSP 缺少 script-src：{csp}"
        assert "object-src 'none'" in csp
        assert "frame-ancestors 'none'" in csp, "应禁止被 iframe 嵌套（点击劫持）"

    def test_csp_blocks_external_script_domains(self, client):
        """CSP 不应允许任何外部脚本域。"""
        resp = client.get("/api/types")
        csp = resp.headers.get("Content-Security-Policy", "")
        for bad in ["https://", "http://", "cdn.jsdelivr", "unpkg", "cdnjs"]:
            assert bad not in csp, f"CSP 不应包含外部源 {bad}：{csp}"
