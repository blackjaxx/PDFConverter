"""端到端验证：真实跑一遍转换，检查产物文件名是否与预期一致。

依赖本机可用工具：pymupdf（必）、soffice（可选，测 Office→PDF）。
缺少的工具对应的用例会跳过。

用法：
    cd web && .venv/bin/python scripts/e2e_check.py
"""
import json
import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pymupdf  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

_TMP = tempfile.mkdtemp(prefix="pdfconv_e2e_")
os.environ["PDFCONV_DATA_DIR"] = _TMP

from app.main import app  # noqa: E402
from app.tools import find_tool  # noqa: E402

def make_pdf(path: Path, text: str = "端到端验证文档") -> Path:
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_textbox(page.rect, text, fontsize=18, fontname="china-s")
    doc.save(path)
    doc.close()
    return path


def wait_job(client, job_id, timeout=90):
    deadline = time.time() + timeout
    while time.time() < deadline:
        job = client.get(f"/api/jobs/{job_id}").json()
        if job["status"] in ("completed", "failed", "cancelled"):
            return job
        time.sleep(0.3)
    raise TimeoutError(job_id)


CASES = [
    # (类型, 文件后缀, 构造文件, 预期产物名后缀, 所需工具)
    ("pdfToPNG", ".pdf", "pdf", "_1.png", "pdftoppm"),
    ("pdfToText", ".pdf", "pdf", "_text.txt", "pdftotext"),
    ("rotatePDF", ".pdf", "pdf", "_rotated.pdf", None),
    ("watermarkPDF", ".pdf", "pdf", "_watermarked.pdf", None),
    ("mergePDF", ".pdf", "pdf", "_merged.pdf", None),
    ("pngToPDF", ".png", "png", "_merged.pdf", None),
    ("wordToPDF", ".txt", "txt", ".pdf", "soffice"),
]


def main():
    work = Path(tempfile.mkdtemp(prefix="pdfconv_e2e_src_"))
    pdf = make_pdf(work / "报告.pdf")

    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 200, 150))
    pix.clear_with(180)
    png = work / "图片.png"
    pix.save(png)

    txt = work / "文档.txt"
    txt.write_text("端到端验证用文本", "utf-8")

    files_map = {"pdf": pdf, "png": png, "txt": txt}

    results = []
    with TestClient(app) as client:
        for type_key, ext, kind, expect_tail, tool in CASES:
            if tool and not find_tool(tool):
                results.append((type_key, "SKIP", f"缺少工具 {tool}"))
                continue

            src = files_map[kind]
            # mergePDF 需要两个文件
            payload = [("files", (src.name, src.open("rb"), "application/octet-stream"))]
            if type_key == "mergePDF":
                payload.append(("files", ("报告2.pdf", pdf.open("rb"), "application/pdf")))

            resp = client.post(
                "/api/jobs",
                data={"type": type_key, "params": json.dumps(
                    {"watermarkText": "机密"} if type_key == "watermarkPDF" else {})},
                files=payload,
            )
            if resp.status_code != 200:
                results.append((type_key, "FAIL", f"提交失败 {resp.status_code}: {resp.text}"))
                continue

            job = wait_job(client, resp.json()["id"])
            if job["status"] != "completed":
                results.append((type_key, "FAIL", f"{job['status']}: {job.get('error')}"))
                continue

            names = [o["name"] for o in job["outputs"]]
            if not names:
                results.append((type_key, "FAIL", "无输出文件"))
                continue

            ok = all(expect_tail in n for n in names)
            results.append((
                type_key,
                "PASS" if ok else "FAIL",
                f"{names}" + ("" if ok else f"（期望含 {expect_tail}）"),
            ))

    print("═══ 端到端产物命名验证 ═══\n")
    failed = 0
    for type_key, status, detail in results:
        marker = {"PASS": "✓", "FAIL": "✗", "SKIP": "-"}[status]
        print(f"{marker} {type_key:<16} {detail}")
        if status == "FAIL":
            failed += 1

    print(f"\n通过 {sum(1 for r in results if r[1]=='PASS')} / "
          f"跳过 {sum(1 for r in results if r[1]=='SKIP')} / 失败 {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
