"""涂黑脱敏测试 —— 验证的是「真删除」，不是「画黑框」。

这是本测试最关键的一条断言：

    画黑框只是视觉遮挡，底层文字仍在文件里，复制粘贴即可还原——
    拿它做脱敏是危险的。因此测试用 `page.get_text()` 检查产物里
    **文字是否已经不在文本层**，而不是检查「那一块是不是黑的」。

如果实现退化成画黑框，`get_text()` 仍会返回原文，本测试立刻失败。
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

try:
    import pymupdf as fitz
except ImportError:
    import fitz


SECRET = "110101199001011234"


def _make_pdf_with_text(path: Path, text: str = SECRET) -> Path:
    """构造一页含敏感文本的 PDF。"""
    doc = fitz.open()
    page = doc.new_page(width=300, height=200)
    page.insert_text((20, 60), text, fontsize=14)
    doc.save(str(path))
    doc.close()
    return path


def _read_text(pdf_path: Path) -> str:
    doc = fitz.open(pdf_path)
    try:
        return "".join(page.get_text() for page in doc)
    finally:
        doc.close()


class TestRedaction:
    """涂黑脱敏的核心行为。"""

    @pytest.mark.asyncio
    async def test_keyword_is_actually_removed_from_text_layer(self, tmp_path):
        """关键词必须从文本层里真正消失——这是「真删除」的判据。"""
        from app.engines import JobContext, _fitz_redact

        src = _make_pdf_with_text(tmp_path / "in.pdf")
        ctx = JobContext(job_id="j", type="redactPDF", inputs=[src],
                         work_dir=tmp_path / "work",
                         params={"redactMode": "text", "redactText": SECRET})
        outs = await _fitz_redact(ctx)

        assert len(outs) == 1
        text = _read_text(outs[0])
        assert SECRET not in text, "敏感文本仍留在文本层——这不是真删除"
        # 原文被整体抹掉，不该留下任何残片
        assert "110101" not in text

    @pytest.mark.asyncio
    async def test_original_file_is_not_modified(self, tmp_path):
        """脱敏不应改动原文件。"""
        from app.engines import JobContext, _fitz_redact

        src = _make_pdf_with_text(tmp_path / "in.pdf")
        ctx = JobContext(job_id="j", type="redactPDF", inputs=[src],
                         work_dir=tmp_path / "work",
                         params={"redactMode": "text", "redactText": SECRET})
        await _fitz_redact(ctx)
        assert SECRET in _read_text(src), "原文件不应被修改"

    @pytest.mark.asyncio
    async def test_multiple_keywords(self, tmp_path):
        from app.engines import JobContext, _fitz_redact

        doc = fitz.open()
        page = doc.new_page(width=300, height=200)
        page.insert_text((20, 60), "ALPHA", fontsize=14)
        page.insert_text((20, 100), "BETA", fontsize=14)
        src = tmp_path / "in.pdf"
        doc.save(str(src))
        doc.close()

        ctx = JobContext(job_id="j", type="redactPDF", inputs=[src],
                         work_dir=tmp_path / "work",
                         params={"redactMode": "text", "redactText": "ALPHA,BETA"})
        outs = await _fitz_redact(ctx)
        text = _read_text(outs[0])
        assert "ALPHA" not in text
        assert "BETA" not in text

    @pytest.mark.asyncio
    async def test_rect_mode_removes_region_content(self, tmp_path):
        """坐标模式：指定矩形内的文字同样被真删除。"""
        from app.engines import JobContext, _fitz_redact

        src = _make_pdf_with_text(tmp_path / "in.pdf")
        ctx = JobContext(job_id="j", type="redactPDF", inputs=[src],
                         work_dir=tmp_path / "work",
                         params={"redactMode": "rects",
                                 "redactRects": "10,40,200,80"})
        outs = await _fitz_redact(ctx)
        text = _read_text(outs[0])
        assert SECRET not in text, "矩形内的敏感文本应被真删除"

    @pytest.mark.asyncio
    async def test_rect_mode_paints_black(self, tmp_path):
        """坐标模式还应在该区域留下黑色覆盖块（视觉上确实被遮住）。"""
        from app.engines import JobContext, _fitz_redact

        src = _make_pdf_with_text(tmp_path / "in.pdf")
        ctx = JobContext(job_id="j", type="redactPDF", inputs=[src],
                         work_dir=tmp_path / "work",
                         params={"redactMode": "rects",
                                 "redactRects": "10,40,200,80"})
        outs = await _fitz_redact(ctx)

        doc = fitz.open(outs[0])
        try:
            page = doc[0]
            pix = page.get_pixmap(clip=fitz.Rect(30, 50, 180, 70))
            # 采样若干点，取中位数判断是否为黑色块
            samples = []
            for x in range(5, pix.width - 5, 7):
                for y in range(2, pix.height - 2, 5):
                    samples.append(pix.pixel(x, y))
            avg = sum(sum(p) for p in samples) / (len(samples) * 3)
            assert avg < 60, f"涂黑区域应接近黑色，实际平均亮度 {avg:.0f}"
        finally:
            doc.close()

    @pytest.mark.asyncio
    async def test_no_match_raises_instead_of_silently_passing(self, tmp_path):
        """一个都没涂到时必须报错——不能让用户以为脱敏成功了。"""
        from app.engines import JobContext, _fitz_redact
        from app.tools import ConversionError

        src = _make_pdf_with_text(tmp_path / "in.pdf")
        ctx = JobContext(job_id="j", type="redactPDF", inputs=[src],
                         work_dir=tmp_path / "work",
                         params={"redactMode": "text", "redactText": "NOT_PRESENT"})
        with pytest.raises(ConversionError):
            await _fitz_redact(ctx)

    @pytest.mark.asyncio
    async def test_empty_keywords_raises(self, tmp_path):
        from app.engines import JobContext, _fitz_redact
        from app.tools import ConversionError

        src = _make_pdf_with_text(tmp_path / "in.pdf")
        ctx = JobContext(job_id="j", type="redactPDF", inputs=[src],
                         work_dir=tmp_path / "work",
                         params={"redactMode": "text", "redactText": ""})
        with pytest.raises(ConversionError):
            await _fitz_redact(ctx)

    @pytest.mark.asyncio
    async def test_empty_rects_raises(self, tmp_path):
        from app.engines import JobContext, _fitz_redact
        from app.tools import ConversionError

        src = _make_pdf_with_text(tmp_path / "in.pdf")
        ctx = JobContext(job_id="j", type="redactPDF", inputs=[src],
                         work_dir=tmp_path / "work",
                         params={"redactMode": "rects", "redactRects": "  "})
        with pytest.raises(ConversionError):
            await _fitz_redact(ctx)

    def test_rect_spec_parsing(self):
        """坐标串解析：忽略非法行，坐标顺序颠倒也能处理。"""
        from app.engines import _parse_rect_specs

        doc = fitz.open()
        page = doc.new_page(width=300, height=200)
        rects = _parse_rect_specs("10,20,100,80\n坏行\n5,6,7\n200,300,100,50", page)
        doc.close()
        assert len(rects) == 2
        # 颠倒的坐标应被规整
        r = rects[1]
        assert r.x0 <= r.x1 and r.y0 <= r.y1


class TestRedactionCatalog:
    """目录与引擎登记。"""

    def test_type_registered(self):
        from app.catalog import TYPES_BY_KEY

        assert "redactPDF" in TYPES_BY_KEY

    def test_engine_registered(self):
        from app.engines import ENGINES

        assert "redactPDF" in ENGINES

    def test_output_suffix(self):
        from app.catalog import output_suffix

        assert output_suffix("redactPDF") == "_redacted"

    def test_password_not_shown_for_redact(self):
        """涂黑类型不应出现「密码」参数。"""
        from app.catalog import TYPES_BY_KEY

        defs = TYPES_BY_KEY["redactPDF"].params()
        keys = {d["key"] for d in defs}
        assert "password" not in keys or all(
            "redactPDF" not in (d.get("onlyFor") or []) for d in defs if d["key"] == "password"
        )
        assert {"redactMode", "redactText", "redactRects"} <= keys
