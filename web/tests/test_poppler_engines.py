"""Poppler 引擎的参数拼装与产物命名测试（不依赖本机安装 CLI 工具）。

`pdftoppm` / `pdftotext` 不一定装在开发机上，这些用例通过替换
`run_checked` 与 `require_tool` 来验证「参数拼装是否正确 + 产物名是否一致」。

这批用例补足 `scripts/e2e_check.py` 在缺少 Poppler 时的覆盖缺口。
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import engines  # noqa: E402
from app.engines import JobContext  # noqa: E402

@pytest.fixture
def pdf_file(tmp_path):
    import pymupdf
    p = tmp_path / "报告.pdf"
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_textbox(page.rect, "测试", fontsize=14, fontname="china-s")
    doc.save(p)
    doc.close()
    return p


@pytest.fixture
def mock_tools(monkeypatch):
    """替换 CLI 调用：记录命令并伪造输出文件。"""
    calls: list[list[str]] = []

    async def fake_run_checked(argv, env=None, timeout=None):
        calls.append(argv)
        # pdftotext 形式：命令行里含 .txt 输出路径
        txt_out = next((Path(a) for a in argv if a.endswith(".txt")), None)
        if txt_out is not None:
            txt_out.parent.mkdir(parents=True, exist_ok=True)
            txt_out.write_text("提取的文本", "utf-8")
        else:
            # pdftoppm 形式：最后一个参数是输出前缀，
            # 实际产出文件的后缀由 -png / -jpeg / -tiff 决定
            fmt = next((a.lstrip("-") for a in argv
                        if a in ("-png", "-jpeg", "-tiff")), "png")
            ext = {"png": "png", "jpeg": "jpg", "tiff": "tiff"}[fmt]
            prefix = Path(argv[-1])
            prefix.parent.mkdir(parents=True, exist_ok=True)
            (prefix.parent / f"{prefix.name}-1.{ext}").write_bytes(b"\x89PNG\r\n")
        return ""

    monkeypatch.setattr(engines, "run_checked", fake_run_checked)
    monkeypatch.setattr(engines, "require_tool", lambda name: f"/usr/bin/{name}")
    return calls


class TestPopplerOutputs:
    async def test_pdf_to_text_suffix_and_args(self, pdf_file, tmp_path, mock_tools):
        """PDF → 文本：产物名应为 `报告_text.txt`，且传入 -f/-l 页码参数。"""
        ctx = JobContext(
            job_id="j1", type="pdfToText", inputs=[pdf_file],
            work_dir=tmp_path / "w1",
            params={"pageRange": {"start": 2, "end": 5}},
            progress=None,
        )
        outs = await engines._poppler_pdf_to_text(ctx)

        assert len(outs) == 1
        assert outs[0].name == "报告_text.txt", outs[0].name

        argv = mock_tools[0]
        assert "-f" in argv and "-l" in argv
        assert argv[argv.index("-f") + 1] == "2"
        assert argv[argv.index("-l") + 1] == "5"

    async def test_pdf_to_png_suffix_and_dpi(self, pdf_file, tmp_path, mock_tools):
        """PDF → PNG：产物名形如 `报告-1.png`，并正确传入 -r DPI。"""
        ctx = JobContext(
            job_id="j2", type="pdfToPNG", inputs=[pdf_file],
            work_dir=tmp_path / "w2",
            params={"dpi": 300},
            progress=None,
        )
        outs = await engines._poppler_pdf_to_images(ctx)

        assert len(outs) == 1
        assert outs[0].name == "报告-1.png", outs[0].name

        argv = mock_tools[0]
        assert "-png" in argv
        assert argv[argv.index("-r") + 1] == "300"

    async def test_pdf_to_jpeg_quality(self, pdf_file, tmp_path, mock_tools):
        """PDF → JPEG：jpegQuality 应通过 -jpegopt 生效。"""
        ctx = JobContext(
            job_id="j3", type="pdfToJPEG", inputs=[pdf_file],
            work_dir=tmp_path / "w3",
            params={"jpegQuality": 60},
            progress=None,
        )
        outs = await engines._poppler_pdf_to_images(ctx)

        assert outs[0].name == "报告-1.jpg", outs[0].name
        argv = mock_tools[0]
        assert "-jpegopt" in argv
        assert argv[argv.index("-jpegopt") + 1] == "quality=60"
