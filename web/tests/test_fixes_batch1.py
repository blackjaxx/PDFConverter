"""第一批修复的回归测试（P0-1 / P0-2 / P0-4 / P1-1）。

覆盖：
  · P0-1 上传限额统计：100MB 限额必须真的放行 100MB，而不是 14MB
  · P1-1 同名上传文件去重：合并 PDF 时同名文件不能互相覆盖
  · P0-4 产物后缀：桌面端与 Web 端共用同一份定义，产物名一致
  · P0-2 Playwright 依赖：requirements 与 Dockerfile 必须声明 playwright

这些测试不需要外部 CLI 工具链，纯逻辑验证，可在 CI 中快速运行。
"""
import io
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import main as main_module  # noqa: E402
from app.catalog import OUTPUT_SUFFIX, output_suffix  # noqa: E402

WEB_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = WEB_DIR.parent


# ────────────────────────── P0-1 上传限额 ──────────────────────────

class TestUploadLimit:
    """v0.6.1：上传限额统计曾把「文件累计字节数」当「本次块大小」累加，
    使总量呈三角数增长——设置 100MB 限额时实际写入 14MB 就触发 413。
    """

    def _post(self, client, payload_bytes: int):
        """上传指定大小的假 PDF。"""
        return client.post(
            "/api/jobs",
            data={"type": "pdfToText", "params": "{}"},
            files={"files": ("big.pdf", io.BytesIO(b"x" * payload_bytes), "application/pdf")},
        )

    def test_limit_counts_bytes_not_cumulative_size(self, client, monkeypatch):
        """限额边界：恰好等于限额应通过，超出应拒绝。"""
        monkeypatch.setattr(main_module, "UPLOAD_LIMIT_MB", 1)
        limit = 1024 * 1024

        # 1MB 整（恰好等于限额）→ 应通过
        resp = self._post(client, limit)
        assert resp.status_code == 200, f"恰好等于限额却被拒：{resp.status_code} {resp.text}"

        # 1MB + 1 字节 → 应拒绝
        resp = self._post(client, limit + 1)
        assert resp.status_code == 413, f"超出限额却放行：{resp.status_code}"

    def test_large_file_not_rejected_early(self, client, monkeypatch):
        """回归核心：原实现在 100MB 限额下约 14MB 就拒绝。"""
        monkeypatch.setattr(main_module, "UPLOAD_LIMIT_MB", 100)
        limit = 100 * 1024 * 1024

        # 50MB —— 原实现会在约 14MB 处就返回 413
        resp = self._post(client, 50 * 1024 * 1024)
        assert resp.status_code == 200, (
            f"50MB 文件被提前拒绝（原始 bug）：{resp.status_code} {resp.text}"
        )

        # 100MB 整（恰好等于限额）—— 原实现同样会失败
        resp = self._post(client, limit)
        assert resp.status_code == 200, (
            f"100MB 文件被提前拒绝（原始 bug）：{resp.status_code} {resp.text}"
        )

    def test_over_limit_cleans_up_partial_files(self, client, monkeypatch):
        """超限时不应在磁盘上留下半截文件与孤儿任务目录。"""
        monkeypatch.setattr(main_module, "UPLOAD_LIMIT_MB", 1)
        limit = 1024 * 1024

        out_dir = main_module.OUTPUT_DIR
        before = set(out_dir.glob("*")) if out_dir.exists() else set()

        resp = self._post(client, limit + 1024)
        assert resp.status_code == 413

        after = set(out_dir.glob("*")) if out_dir.exists() else set()
        new_dirs = after - before

        # 超限后不应留下任何新的任务目录（半截文件与孤儿目录都应被清理）
        assert not new_dirs, f"超限后残留了任务目录：{new_dirs}"
        # 目录内也不该有半截文件
        for d in after:
            for f in d.rglob("*"):
                if f.is_file():
                    assert f.stat().st_size <= limit, (
                        f"超限后残留了半截文件：{f}（{f.stat().st_size} 字节）"
                    )


# ────────────────────────── P1-1 同名文件去重 ──────────────────────────

class TestDuplicateFilenames:
    """v0.6.1：_sanitize 不做去重，两个同名上传文件会互相覆盖，
    而 mergePDF 的「至少 2 个文件」校验是在上传**前**用原始列表判定的，
    于是会顺利通过校验，直到合并时才缺文件。"""

    def test_same_name_files_do_not_overwrite(self, client):
        resp = client.post(
            "/api/jobs",
            data={"type": "mergePDF", "params": "{}"},
            files=[
                ("files", ("合同.pdf", io.BytesIO(b"first"), "application/pdf")),
                ("files", ("合同.pdf", io.BytesIO(b"second"), "application/pdf")),
            ],
        )
        assert resp.status_code == 200, resp.text

        job_id = resp.json()["id"]
        job = client.get(f"/api/jobs/{job_id}").json()

        # 两个输入都在，且文件名不同
        assert len(job["inputNames"]) == 2, f"输入文件丢失：{job['inputNames']}"
        assert len(set(job["inputNames"])) == 2, f"同名文件未去重：{job['inputNames']}"
        # 第二个文件带序号后缀
        assert job["inputNames"][1] == "合同(2).pdf", job["inputNames"]

    def test_duplicate_names_helper(self):
        """直接验证 _unique_name 的去重逻辑。"""
        used: set[str] = set()
        a = main_module._unique_name("a.pdf", used)
        used.add(a)
        b = main_module._unique_name("a.pdf", used)
        used.add(b)
        c = main_module._unique_name("a.pdf", used)
        assert a == "a.pdf"
        assert b == "a(2).pdf"
        assert c == "a(3).pdf"


# ────────────────────────── P0-4 产物后缀一致 ──────────────────────────

class TestOutputSuffix:
    """v0.6.1：桌面版用 _\\(rawValue) 做后缀，Web 版用语义名，
    同一份文件在两端转出不同名字。现在共用同一份定义。"""

    EXPECTED = {
        "pdfToPNG": "", "pdfToJPEG": "", "pdfToTIFF": "",
        "pngToPDF": "_merged", "jpegToPDF": "_merged",
        "pdfToText": "_text",
        "wordToPDF": "", "excelToPDF": "", "pptToPDF": "",
        "pdfToWord": "", "pdfToExcel": "", "htmlToPDF": "",
        "compressPDF": "_compressed", "mergePDF": "_merged",
        "splitPDF": "_split", "rotatePDF": "_rotated",
        "watermarkPDF": "_watermarked", "encryptPDF": "_encrypted",
        "decryptPDF": "_decrypted", "ocrSearchablePDF": "_ocr",
        "pdfAISummary": "_summary", "pdfAITranslate": "_translated",
        "pdfAIToMarkdown": "_md",
        "deletePages": "_pagesRemoved", "extractPages": "_extracted",
        "reorderPages": "_reordered", "signPDF": "_signed",
        # redactPDF 仅 Web 端提供（PDFKit 无 redaction API），但后缀表两端一致
        "redactPDF": "_redacted",
    }

    def test_all_types_defined(self):
        assert set(OUTPUT_SUFFIX) == set(self.EXPECTED), (
            f"后缀表类型不匹配，缺少：{set(self.EXPECTED) - set(OUTPUT_SUFFIX)}"
        )

    def test_suffix_values_match_expected(self):
        for key, expected in self.EXPECTED.items():
            assert output_suffix(key) == expected, f"{key} 后缀应为 {expected!r}"

    def test_unknown_type_returns_empty(self):
        assert output_suffix("notAType") == ""

    def test_swift_and_python_definitions_in_sync(self):
        """跨语言校验：直接调用仓库里的校验脚本。"""
        import subprocess
        script = REPO_ROOT / "Scripts" / "verify_output_suffix.py"
        result = subprocess.run(
            [sys.executable, str(script)], capture_output=True, text=True
        )
        assert result.returncode == 0, (
            f"Swift ↔ Python 后缀不一致：\n{result.stdout}\n{result.stderr}"
        )


# ────────────────────────── P0-2 Playwright 依赖 ──────────────────────────

class TestPlaywrightDependency:
    """v0.6.1：requirements.txt 与 Dockerfile 均缺 playwright，
    导致容器内「网页 → PDF」必然失败（smoke_test 曾把它列为预期失败）。"""

    def test_requirements_declares_playwright(self):
        req = (WEB_DIR / "requirements.txt").read_text("utf-8")
        assert "playwright" in req.lower(), "requirements.txt 未声明 playwright"

    def test_dockerfile_installs_chromium(self):
        dockerfile = (WEB_DIR / "Dockerfile").read_text("utf-8")
        assert "playwright install" in dockerfile, "Dockerfile 未执行 playwright install"
        assert "chromium" in dockerfile.lower(), "Dockerfile 未安装 chromium"

    def test_html_to_pdf_engine_present(self):
        """引擎本身确实依赖 playwright（说明依赖是必需的，而非多余声明）。"""
        engines = (WEB_DIR / "app" / "engines.py").read_text("utf-8")
        assert "playwright" in engines.lower()
