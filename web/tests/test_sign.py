"""可见签名测试（Web 端 PyMuPDF 实现）。

这里的签名是**可见签名**：签名图片或签名文字被写到 PDF 页面上，
签名人 / 日期写进 PDF 元数据。它**不是** PKCS#7 数字证书签名——
证书签名需要证书导入、密钥管理与合规验证，是另一个量级的工程，
项目明确不做，并在文档中写清这一点。
"""
import base64
import io
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

try:
    import pymupdf as fitz
except ImportError:
    import fitz


def _make_pdf(path: Path, page_count: int = 2) -> Path:
    doc = fitz.open()
    for i in range(page_count):
        page = doc.new_page(width=300, height=200)
        page.insert_text((20, 30), f"body-{i}", fontsize=11)
    doc.save(str(path))
    doc.close()
    return path


def _png_bytes() -> bytes:
    """生成一张小的签名图片（PNG 字节）。"""
    ctx = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 40, 20), False)
    ctx.clear_with(0)
    data = ctx.tobytes("png")
    return data


def _data_url(payload: bytes) -> str:
    return "data:image/png;base64," + base64.b64encode(payload).decode("ascii")


class TestSignature:
    """签名的核心行为。"""

    @pytest.mark.asyncio
    async def test_text_signature_is_written(self, tmp_path):
        from app.engines import JobContext, _fitz_sign

        src = _make_pdf(tmp_path / "in.pdf")
        ctx = JobContext(job_id="j", type="signPDF", inputs=[src],
                         work_dir=tmp_path / "work",
                         params={"signMode": "text", "signText": "张三",
                                 "signerName": "张三", "signPage": 1})
        outs = await _fitz_sign(ctx)

        doc = fitz.open(outs[0])
        try:
            text = doc[0].get_text()
            assert "张三" in text, "签名文字应出现在页面上"
            assert doc.metadata.get("author") == "张三", "签名人应写入元数据"
        finally:
            doc.close()

    @pytest.mark.asyncio
    async def test_image_signature_is_embedded(self, tmp_path):
        from app.engines import JobContext, _fitz_sign

        src = _make_pdf(tmp_path / "in.pdf")
        ctx = JobContext(job_id="j", type="signPDF", inputs=[src],
                         work_dir=tmp_path / "work",
                         params={"signMode": "image", "signImage": _data_url(_png_bytes()),
                                 "signerName": "李四"})
        outs = await _fitz_sign(ctx)

        doc = fitz.open(outs[0])
        try:
            # 签名默认落在最后一页（_make_pdf 默认 2 页）
            images = doc[doc.page_count - 1].get_images(full=True)
            assert len(images) >= 1, "签名图片应被嵌入页面"
            assert doc.metadata.get("author") == "李四"
        finally:
            doc.close()

    @pytest.mark.asyncio
    async def test_default_page_is_last(self, tmp_path):
        """signPage 留空时默认签在最后一页。"""
        from app.engines import JobContext, _fitz_sign

        src = _make_pdf(tmp_path / "in.pdf", page_count=3)
        ctx = JobContext(job_id="j", type="signPDF", inputs=[src],
                         work_dir=tmp_path / "work",
                         params={"signMode": "text", "signText": "签名",
                                 "signerName": "王五"})
        outs = await _fitz_sign(ctx)

        doc = fitz.open(outs[0])
        try:
            assert "body-2" in doc[2].get_text()
            assert "签名" in doc[2].get_text(), "应签在最后一页"
            assert "签名" not in doc[0].get_text()
        finally:
            doc.close()

    @pytest.mark.asyncio
    async def test_page_out_of_range_raises(self, tmp_path):
        from app.engines import JobContext, _fitz_sign
        from app.tools import ConversionError

        src = _make_pdf(tmp_path / "in.pdf", page_count=2)
        ctx = JobContext(job_id="j", type="signPDF", inputs=[src],
                         work_dir=tmp_path / "work",
                         params={"signMode": "text", "signText": "签名",
                                 "signerName": "王五", "signPage": 9})
        with pytest.raises(ConversionError):
            await _fitz_sign(ctx)

    @pytest.mark.asyncio
    async def test_text_mode_requires_signer_name(self, tmp_path):
        from app.engines import JobContext, _fitz_sign
        from app.tools import ConversionError

        src = _make_pdf(tmp_path / "in.pdf")
        ctx = JobContext(job_id="j", type="signPDF", inputs=[src],
                         work_dir=tmp_path / "work",
                         params={"signMode": "text", "signText": "签名", "signerName": ""})
        with pytest.raises(ConversionError):
            await _fitz_sign(ctx)

    @pytest.mark.asyncio
    async def test_image_mode_requires_image(self, tmp_path):
        from app.engines import JobContext, _fitz_sign
        from app.tools import ConversionError

        src = _make_pdf(tmp_path / "in.pdf")
        ctx = JobContext(job_id="j", type="signPDF", inputs=[src],
                         work_dir=tmp_path / "work",
                         params={"signMode": "image", "signImage": "", "signerName": "赵六"})
        with pytest.raises(ConversionError):
            await _fitz_sign(ctx)

    @pytest.mark.asyncio
    async def test_position_changes_placement(self, tmp_path):
        """不同位置标识应把签名放到不同的角落。"""
        from app.engines import JobContext, _fitz_sign

        src = _make_pdf(tmp_path / "in.pdf")
        boxes = {}
        for pos in ("br", "tl"):
            ctx = JobContext(job_id="j", type="signPDF", inputs=[src],
                             work_dir=tmp_path / "work",
                             params={"signMode": "image",
                                     "signImage": _data_url(_png_bytes()),
                                     "signerName": "孙七", "signPosition": pos})
            outs = await _fitz_sign(ctx)
            doc = fitz.open(outs[0])
            try:
                page = doc[doc.page_count - 1]
                boxes[pos] = page.get_image_rects(page.get_images(full=True)[0][0])[0]
            finally:
                doc.close()

        assert boxes["br"].x0 > boxes["tl"].x0, "右下角的签名应比左上角更靠右"
        assert boxes["br"].y0 > boxes["tl"].y0, "右下角的签名应比左上角更靠下"

    @pytest.mark.asyncio
    async def test_all_four_positions(self, tmp_path):
        """四个角落的位置必须各归其位。

        注意 PyMuPDF 的 y 轴向下（原点左上角），
        桌面版 PDFKit 的 y 轴向上（原点左下角）——
        两端实现必须各自换算，位置名代表的**视觉位置**必须一致。
        """
        from app.engines import JobContext, _fitz_sign

        src = _make_pdf(tmp_path / "in.pdf")
        boxes = {}
        for pos in ("br", "bl", "tr", "tl"):
            ctx = JobContext(job_id="j", type="signPDF", inputs=[src],
                             work_dir=tmp_path / "work",
                             params={"signMode": "image",
                                     "signImage": _data_url(_png_bytes()),
                                     "signerName": "孙七", "signPosition": pos})
            outs = await _fitz_sign(ctx)
            doc = fitz.open(outs[0])
            try:
                page = doc[doc.page_count - 1]
                boxes[pos] = page.get_image_rects(page.get_images(full=True)[0][0])[0]
            finally:
                doc.close()

        page_w, page_h = 300, 200
        mid_x, mid_y = page_w / 2, page_h / 2
        # 右 = x0 大于中线，左 = x0 小于中线
        assert boxes["br"].x0 > mid_x and boxes["tr"].x0 > mid_x
        assert boxes["bl"].x0 < mid_x and boxes["tl"].x0 < mid_x
        # PyMuPDF y 向下：底部 = y0 大于中线，顶部 = y0 小于中线
        assert boxes["br"].y0 > mid_y and boxes["bl"].y0 > mid_y
        assert boxes["tr"].y0 < mid_y and boxes["tl"].y0 < mid_y

    def test_rect_calculation(self):
        """位置标识 → 矩形换算。"""
        from app.engines import _sign_rect

        doc = fitz.open()
        page = doc.new_page(width=300, height=200)
        br = _sign_rect(page, "br", "", 100, 40)
        tl = _sign_rect(page, "tl", "", 100, 40)
        page_rect = page.rect          # close 之后 page 会失效，需先取值
        doc.close()
        assert br.x0 > tl.x0
        assert br.y0 > tl.y0
        assert br.x1 <= page_rect.x1 and br.y1 <= page_rect.y1

    def test_invalid_payload_raises(self):
        from app.engines import _decode_image_payload
        from app.tools import ConversionError

        with pytest.raises(ConversionError):
            _decode_image_payload("")


class TestSignatureCatalog:
    """目录与引擎登记。"""

    def test_type_registered(self):
        from app.catalog import TYPES_BY_KEY

        assert "signPDF" in TYPES_BY_KEY

    def test_engine_registered(self):
        from app.engines import ENGINES

        assert "signPDF" in ENGINES

    def test_output_suffix(self):
        from app.catalog import output_suffix

        assert output_suffix("signPDF") == "_signed"

    def test_params_present(self):
        from app.catalog import TYPES_BY_KEY

        keys = {d["key"] for d in TYPES_BY_KEY["signPDF"].params()}
        assert {"signMode", "signImage", "signText", "signerName",
                "signDate", "signPage", "signPosition"} <= keys
