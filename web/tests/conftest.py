"""pytest 共享 fixture —— 把数据目录指向临时位置，避免污染真实 data/。"""
import os
import shutil
import sys
import tempfile
from pathlib import Path

import pytest

# 必须在导入 app 之前设置环境变量：config.py 在模块加载时读取它
_TMP_DATA = tempfile.mkdtemp(prefix="pdfconv_test_")
os.environ["PDFCONV_DATA_DIR"] = _TMP_DATA

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient  # noqa: E402

from app import main as main_module  # noqa: E402
from app.main import app  # noqa: E402

@pytest.fixture(scope="session")
def client():
    """FastAPI 测试客户端（不启动真实服务器）。"""
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def clean_outputs():
    """每个用例前后清空输出目录。

    上传类用例会写入真实文件（限额测试故意上传几十 MB），
    若不清空，后面的用例会扫到前一个用例的残留，导致相互干扰。
    """
    out_dir = main_module.OUTPUT_DIR
    if out_dir.exists():
        shutil.rmtree(out_dir, ignore_errors=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    yield out_dir
    shutil.rmtree(out_dir, ignore_errors=True)
