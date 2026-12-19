"""页面管理功能测试（删除页 / 提取页 / 重排页）+ 页码语法解析测试。

与桌面版 `PageToolsTests.swift` 用同一批用例锁定语义——两端各写一份实现，
靠同样的断言防止语义漂移（这正是 `Scripts/verify_output_suffix.py`
那类跨端校验脚本要防的问题）。
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import page_selection  # noqa: E402

try:  # PyMuPDF >= 1.26 推荐新包名
    import pymupdf as fitz
except ImportError:
    import fitz


# ────────────────────────── 测试夹具 ──────────────────────────

def _make_pdf(path: Path, page_count: int) -> Path:
    """构造一份指定页数的 PDF。

    每页写入一个可区分的文本标记（"PAGE-<n>"），这样测试可以读回产物里的
    文本来判断页序——比用颜色或尺寸更贴近真实内容，且不受渲染影响。
    """
    doc = fitz.open()
    for i in range(page_count):
        page = doc.new_page(width=200, height=300)
        page.insert_text((20, 40), f"PAGE-{i}", fontsize=18)
    doc.save(str(path))
    doc.close()
    return path


def _page_markers(pdf_path: Path) -> list[str]:
    """读回 PDF 每一页的文本标记，返回原始页号序列。

    例如删除第 2 页后，产物里剩下 3 页，标记是 ["PAGE-0", "PAGE-2", "PAGE-3"]。
    """
    doc = fitz.open(pdf_path)
    try:
        markers = []
        for page in doc:
            text = page.get_text().strip()
            assert text.startswith("PAGE-"), f"页面文本标记异常: {text!r}"
            markers.append(text.split("-", 1)[1])
        return markers
    finally:
        doc.close()


# ────────────────────────── 页码语法解析 ──────────────────────────

class TestPageSelectionParser:
    """页码表达式解析——必须与桌面端 PageSelectionParser 语义一致。"""

    def test_single_page(self):
        assert page_selection.parse("5") == [5]

    def test_range(self):
        assert page_selection.parse("1-3") == [1, 2, 3]

    def test_mixed_selection(self):
        assert page_selection.parse("1-3,5,8-10") == [1, 2, 3, 5, 8, 9, 10]

    def test_deduplicates_keeping_first_occurrence(self):
        assert page_selection.parse("3,1,3") == [3, 1]

    def test_swaps_reversed_range(self):
        assert page_selection.parse("5-2") == [2, 3, 4, 5]

    def test_accepts_chinese_separators(self):
        assert page_selection.parse("1-2，4 6") == [1, 2, 4, 6]

    def test_empty_input(self):
        assert page_selection.parse(None) == []
        assert page_selection.parse("") == []
        assert page_selection.parse("   ") == []

    def test_ignores_invalid_tokens(self):
        assert page_selection.parse("abc,2") == [2]
        assert page_selection.parse("0,-3") == []

    def test_preserves_written_order(self):
        """关键语义：保持书写顺序——重排功能依赖这一点。"""
        assert page_selection.parse("5,1,3") == [5, 1, 3]

    def test_parse_sorted_returns_ascending(self):
        assert page_selection.parse_sorted("5,1,3") == [1, 3, 5]


# ────────────────────────── 引擎行为 ──────────────────────────

class TestPageToolsEngines:
    """三个页面操作的实际行为验证。"""

    @pytest.mark.asyncio
    async def test_delete_pages_removes_selected_pages(self, tmp_path):
        from app.engines import JobContext, _fitz_delete_pages

        src = _make_pdf(tmp_path / "input.pdf", 5)
        ctx = JobContext(job_id="j", type="deletePages", inputs=[src],
                         work_dir=tmp_path / "work", params={"pageSelection": "2"})
        outs = await _fitz_delete_pages(ctx)
        assert len(outs) == 1
        assert _page_markers(outs[0]) == ["0", "2", "3", "4"]

    @pytest.mark.asyncio
    async def test_delete_pages_removes_range(self, tmp_path):
        from app.engines import JobContext, _fitz_delete_pages

        src = _make_pdf(tmp_path / "input.pdf", 6)
        ctx = JobContext(job_id="j", type="deletePages", inputs=[src],
                         work_dir=tmp_path / "work", params={"pageSelection": "2-3"})
        outs = await _fitz_delete_pages(ctx)
        assert _page_markers(outs[0]) == ["0", "3", "4", "5"]

    @pytest.mark.asyncio
    async def test_delete_pages_without_selection_raises(self, tmp_path):
        from app.engines import JobContext, _fitz_delete_pages
        from app.tools import ConversionError

        src = _make_pdf(tmp_path / "input.pdf", 3)
        ctx = JobContext(job_id="j", type="deletePages", inputs=[src],
                         work_dir=tmp_path / "work", params={})
        with pytest.raises(ConversionError):
            await _fitz_delete_pages(ctx)

    @pytest.mark.asyncio
    async def test_delete_pages_out_of_range_raises(self, tmp_path):
        from app.engines import JobContext, _fitz_delete_pages
        from app.tools import ConversionError

        src = _make_pdf(tmp_path / "input.pdf", 3)
        ctx = JobContext(job_id="j", type="deletePages", inputs=[src],
                         work_dir=tmp_path / "work", params={"pageSelection": "9"})
        with pytest.raises(ConversionError):
            await _fitz_delete_pages(ctx)

    @pytest.mark.asyncio
    async def test_delete_all_pages_raises(self, tmp_path):
        from app.engines import JobContext, _fitz_delete_pages
        from app.tools import ConversionError

        src = _make_pdf(tmp_path / "input.pdf", 2)
        ctx = JobContext(job_id="j", type="deletePages", inputs=[src],
                         work_dir=tmp_path / "work", params={"pageSelection": "1-2"})
        with pytest.raises(ConversionError):
            await _fitz_delete_pages(ctx)

    @pytest.mark.asyncio
    async def test_extract_pages_produces_selected_pages_only(self, tmp_path):
        from app.engines import JobContext, _fitz_extract_pages

        src = _make_pdf(tmp_path / "input.pdf", 5)
        ctx = JobContext(job_id="j", type="extractPages", inputs=[src],
                         work_dir=tmp_path / "work", params={"pageSelection": "2,4"})
        outs = await _fitz_extract_pages(ctx)
        assert _page_markers(outs[0]) == ["1", "3"]
        # 原文件不应被修改
        assert _page_markers(src) == ["0", "1", "2", "3", "4"]

    @pytest.mark.asyncio
    async def test_reorder_pages_follows_written_order(self, tmp_path):
        from app.engines import JobContext, _fitz_reorder_pages

        src = _make_pdf(tmp_path / "input.pdf", 5)
        ctx = JobContext(job_id="j", type="reorderPages", inputs=[src],
                         work_dir=tmp_path / "work", params={"pageOrder": "5,1,3"})
        outs = await _fitz_reorder_pages(ctx)
        # 未点名的第 2、4 页按原顺序补到末尾
        assert _page_markers(outs[0]) == ["4", "0", "2", "1", "3"]

    @pytest.mark.asyncio
    async def test_reorder_pages_keeps_remaining_pages(self, tmp_path):
        from app.engines import JobContext, _fitz_reorder_pages

        src = _make_pdf(tmp_path / "input.pdf", 4)
        ctx = JobContext(job_id="j", type="reorderPages", inputs=[src],
                         work_dir=tmp_path / "work", params={"pageOrder": "3"})
        outs = await _fitz_reorder_pages(ctx)
        assert _page_markers(outs[0]) == ["2", "0", "1", "3"]


# ────────────────────────── 目录与命名 ──────────────────────────

class TestCatalogCoverage:
    """三个新类型必须在目录、引擎表与产物后缀表里齐全。"""

    def test_types_registered(self):
        from app.catalog import TYPES_BY_KEY

        for key in ("deletePages", "extractPages", "reorderPages"):
            assert key in TYPES_BY_KEY, f"{key} 未登记到 catalog.TYPES"

    def test_engines_registered(self):
        from app.engines import ENGINES

        for key in ("deletePages", "extractPages", "reorderPages"):
            assert key in ENGINES, f"{key} 未登记到 ENGINES"

    def test_output_suffixes(self):
        from app.catalog import output_suffix

        assert output_suffix("deletePages") == "_pagesRemoved"
        assert output_suffix("extractPages") == "_extracted"
        assert output_suffix("reorderPages") == "_reordered"

    def test_page_manage_category_params(self):
        """三个类型都要有参数，且页码参数只对删除 / 提取生效。"""
        from app.catalog import TYPES_BY_KEY

        for key in ("deletePages", "extractPages"):
            defs = TYPES_BY_KEY[key].params()
            selection = [d for d in defs if d["key"] == "pageSelection"]
            assert selection, f"{key} 缺少 pageSelection 参数"
            assert set(selection[0]["onlyFor"]) == {"deletePages", "extractPages"}

        order = [d for d in TYPES_BY_KEY["reorderPages"].params() if d["key"] == "pageOrder"]
        assert order, "reorderPages 缺少 pageOrder 参数"
        assert order[0]["onlyFor"] == "reorderPages"
