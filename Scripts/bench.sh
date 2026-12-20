#!/usr/bin/env bash
#
# PDFConverter —— 基准测试入口
#
# 测 PDF→PNG / OCR / 压缩 / 线性化 四条路径的耗时与峰值内存，
# 用来回答「一页几秒」「内存多少」「比竞品快吗」这类问题。
#
# 样本是确定性生成的（bench/samples/），所以数字可跨机器比较。
# 缺少某个外部工具时**跳过该项并如实说明**，不报错。
#
# 用法：
#   Scripts/bench.sh                # 完整跑（10 页 + 100 页）
#   Scripts/bench.sh --quick        # 只跑 10 页（CI 快速通道）
#   Scripts/bench.sh --markdown     # 只输出 Markdown 表格

set -uo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT" || exit 2

# PyMuPDF 是样本生成的依赖，而它是 Web 端的依赖 → 优先用 Web 的虚拟环境
PYTHON=""
for candidate in "web/.venv/bin/python" ".venv/bin/python" "python3" "python"; do
  if command -v "$candidate" >/dev/null 2>&1; then
    if "$candidate" -c "import pymupdf" >/dev/null 2>&1; then
      PYTHON="$candidate"
      break
    fi
    # 还没装 PyMuPDF 时，先记下这个解释器，后面给出提示
    [ -z "$PYTHON" ] && PYTHON="$candidate"
  fi
done

if [ -z "$PYTHON" ]; then
  echo "❌ 找不到可用的 Python 解释器" >&2
  exit 2
fi

if ! "$PYTHON" -c "import pymupdf" >/dev/null 2>&1; then
  echo "⚠ 未找到 PyMuPDF（生成样本需要它）" >&2
  echo "  安装：pip install pymupdf，或 cd web && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt" >&2
  exit 2
fi

exec "$PYTHON" "$REPO_ROOT/Scripts/bench.py" "$@"
