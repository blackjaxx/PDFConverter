"""全局配置 —— 全部通过环境变量覆盖，Docker 部署时最常用。"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
WEB_DIR = BASE_DIR.parent
DATA_DIR = Path(os.environ.get("PDFCONV_DATA_DIR", WEB_DIR / "data"))
OUTPUT_DIR = DATA_DIR / "outputs"

# 上传与并发限制
UPLOAD_LIMIT_MB = int(os.environ.get("PDFCONV_UPLOAD_LIMIT_MB", "100"))
MAX_CONCURRENT = max(1, int(os.environ.get("PDFCONV_MAX_CONCURRENT", "2")))

# 可选访问令牌：设置后所有 /api/* 请求需携带 X-Access-Token 头或 ?token= 参数
ACCESS_TOKEN = os.environ.get("PDFCONV_ACCESS_TOKEN", "")

# DeepSeek（桌面版存 Keychain；Web 版放服务器环境变量，也可由前端按次携带）
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEEPSEEK_MODEL = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")

# 子进程单命令超时（秒）
TOOL_TIMEOUT = int(os.environ.get("PDFCONV_TOOL_TIMEOUT", "600"))

# ── 资源回收（v0.6.3 新增）──
#
# 此前任务与产物**只增不减**：任务字典永不淘汰，`data/outputs/` 下的
# 输入 / 输出 / 中间文件也永不删除。对一个宣称可以部署在 NAS / 云主机
# 上的多用户服务，这意味着磁盘最终会被写满。
#
# 现在引入两道闸门：
#   1. 任务 TTL：任务完成后超过 PDFCONV_JOB_TTL_HOURS 小时自动清理
#   2. 磁盘配额：outputs 目录超过 PDFCONV_MAX_DISK_GB 时拒绝新任务

# 任务保留时长（小时），0 表示不启用 TTL 清理
JOB_TTL_HOURS = int(os.environ.get("PDFCONV_JOB_TTL_HOURS", "24"))

# 磁盘配额（GB），0 表示不限制
MAX_DISK_GB = int(os.environ.get("PDFCONV_MAX_DISK_GB", "5"))

# 清理任务的检查间隔（秒）
CLEANUP_INTERVAL_SECONDS = int(os.environ.get("PDFCONV_CLEANUP_INTERVAL", "600"))
