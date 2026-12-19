"""FastAPI 入口 —— 路由、上传、SSE、静态页面。"""
import asyncio
import hmac
import json
import os
import re
import secrets
import shutil
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles

from .auth import Identity, UserStore, hash_token
from .catalog import CATEGORIES, TYPES_BY_KEY, category_name_key, type_brief

try:                      # PyMuPDF >= 1.26 推荐新包名
    import pymupdf as fitz
except ImportError:
    import fitz
from .config import (
    ACCESS_TOKEN,
    DATA_DIR,
    DEEPSEEK_API_KEY,
    JOB_TTL_HOURS,
    MAX_DISK_GB,
    OUTPUT_DIR,
    UPLOAD_LIMIT_MB,
    WEB_DIR,
)
from .orchestrator import orchestrator
from .tools import INSTALL_INFO, find_tool

@asynccontextmanager
async def lifespan(_app: FastAPI):
    """应用生命周期 —— 取代已废弃的 `@app.on_event("startup"/"shutdown")`。

    FastAPI 0.93 起 `on_event` 被标记为废弃，未来版本会移除；
    官方推荐用 lifespan 上下文管理器。
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 未设置访问令牌时给出醒目告警 —— 服务会**完全开放**，
    # 公网部署时任何人都能上传文件、消耗服务器资源。
    if not ACCESS_TOKEN:
        print(
            "\n"
            "  ╔══════════════════════════════════════════════════════╗\n"
            "  ║  警告：未设置 PDFCONV_ACCESS_TOKEN，服务完全开放！      ║\n"
            "  ║  任何人都可以上传文件并消耗服务器资源。                ║\n"
            "  ║  公网部署请务必设置该环境变量。                        ║\n"
            "  ╚══════════════════════════════════════════════════════╝\n",
            flush=True,
        )

    orchestrator.start()
    try:
        yield
    finally:
        await orchestrator.stop()


app = FastAPI(title="PDF Converter Web", version="1.0.0", lifespan=lifespan)


# ── 下载票据（v0.6.3）──
#
# 前端的下载链接是普通 `<a href>`，无法带自定义请求头，
# 而令牌走的是 `X-Access-Token` 头。这里用短时效一次性票据中转。
DOWNLOAD_TICKETS: dict[str, dict] = {}
DOWNLOAD_TICKET_TTL = 300   # 5 分钟


# ── 可选访问令牌 ──

# 用户库：令牌只存哈希（SHA-256），明文仅在签发时返回一次
users = UserStore(DATA_DIR / "users.db")

async def require_token(request: Request) -> Identity:
    """校验访问令牌，返回当前身份。

    三种身份：
    - `admin`：主令牌（环境变量 `PDFCONV_ACCESS_TOKEN`）——可管理用户、看全部任务
    - `user`：子账号令牌（由管理员签发）——只看得到自己的任务
    - `anonymous`：未启用鉴权时的匿名访问——行为与从前完全一致

    v0.6.3 加固：
    - 用 `secrets.compare_digest` 而非 `!=` 比较，避免时序侧信道
      （`!=` 会在首个不匹配字符处提前返回，攻击者可逐字节试探）
    - 令牌只从 `X-Access-Token` 头读取，不再接受 `?token=` 查询参数——
      URL 会被写进 access log、反向代理日志与浏览器历史
    """
    token = request.headers.get("X-Access-Token") or ""

    # 未设置主令牌 → 匿名模式：不拦截，但也不做任务隔离（保持旧行为）
    if not ACCESS_TOKEN:
        return Identity(kind="anonymous", name="anonymous")

    if not token:
        raise HTTPException(status_code=401, detail="缺少访问令牌（X-Access-Token 头）")

    # 常量时间比较：无论是否匹配，耗时都相同
    if hmac.compare_digest(token, ACCESS_TOKEN):
        return Identity(kind="admin", name="admin", token_hash=hash_token(token))

    # 子账号令牌
    identity = users.verify(token)
    if identity is not None:
        return identity

    raise HTTPException(status_code=401, detail="访问令牌无效")


def _owned_job(job_id: str, identity: Identity):
    """取出任务并校验归属。

    越权时返回 **404 而不是 403**——403 会泄露「这个任务确实存在」，
    对多用户部署是不必要的信息披露。
    """
    job = orchestrator.jobs.get(job_id)
    if job is None or not identity.owns(job.owner):
        raise HTTPException(404, "任务不存在")
    return job


# ── 工具与类型目录 ──

def tool_status() -> dict:
    names = ["pdftoppm", "pdftotext", "qpdf", "gs", "soffice", "tesseract"]
    status = {name: bool(find_tool(name)) for name in names}
    try:
        import playwright  # noqa: F401
        status["playwright"] = True
    except ImportError:
        status["playwright"] = False
    return status


@app.get("/api/health")
async def health():
    return {"ok": True}


@app.get("/api/me")
async def whoami(identity: Identity = Depends(require_token)):
    """返回当前身份。

    前端用它显示「当前以谁的身份登录」，也让用户确认令牌是否生效。
    """
    return {
        "kind": identity.kind,
        "name": identity.name,
        "isAdmin": identity.is_admin,
        "userCount": users.count_active() if identity.is_admin else 0,
    }


@app.get("/api/users")
async def list_users(identity: Identity = Depends(require_token)):
    """列出全部用户（仅管理员）。"""
    if not identity.is_admin:
        raise HTTPException(403, "仅管理员可查看用户列表")
    return {"users": users.list_users()}


@app.post("/api/users")
async def create_user(request: Request,
                      identity: Identity = Depends(require_token)):
    """签发一个新用户的令牌（仅管理员）。

    请求体：`{"name": "张三"}`（name 可省略）。
    响应里的 `token` **只出现这一次**——服务端只存哈希，之后无法再取回。
    """
    if not identity.is_admin:
        raise HTTPException(403, "仅管理员可创建用户")
    try:
        body = await request.json()
    except Exception:  # noqa: BLE001 —— 空 body 也允许
        body = {}
    name = str(body.get("name") or "").strip() if isinstance(body, dict) else ""
    token, clean = users.create_user(name)
    return {"name": clean, "token": token,
            "note": "令牌仅显示这一次，请立即保存"}


@app.delete("/api/users/{token}")
async def revoke_user(token: str, identity: Identity = Depends(require_token)):
    """撤销某个用户的令牌（仅管理员）。"""
    if not identity.is_admin:
        raise HTTPException(403, "仅管理员可撤销用户")
    if not users.revoke(token):
        raise HTTPException(404, "未找到该用户令牌")
    return {"revoked": True}


@app.get("/api/tools")
async def api_tools(identity: Identity = Depends(require_token)):
    return {"tools": tool_status(), "hasServerKey": bool(DEEPSEEK_API_KEY),
            "install": INSTALL_INFO}


@app.get("/api/types")
async def api_types(identity: Identity = Depends(require_token)):
    status = tool_status()
    result = []
    for cat_key, _ in CATEGORIES:
        for t in TYPES_BY_KEY.values():
            if t.category == cat_key:
                result.append(type_brief(t, status, bool(DEEPSEEK_API_KEY)))
    return {
        "categories": [
            {"key": k, "display": d, "nameKey": category_name_key(k)} for k, d in CATEGORIES
        ],
        "types": result,
    }


# ── 任务 ──

_SAFE_NAME = re.compile(r"[\\/:*?\"<>|\x00-\x1f]")


def _sanitize(name: str) -> str:
    name = _SAFE_NAME.sub("_", Path(name).name).strip() or "file"
    return name[:150]


def _unique_name(name: str, used: set[str]) -> str:
    """生成不与已用文件名冲突的安全名。

    v0.6.1 修复：此前 `_sanitize` 不做去重，用户从不同目录各选一个
    `合同.pdf` 合并时，第二个文件会直接覆盖第一个——而 `mergePDF` 的
    「至少 2 个文件」校验是在上传**前**用原始 file_list 判定的，所以会
    顺利通过校验，直到合并时才缺文件。重名时追加 `(2)`、`(3)` 序号。
    """
    if name not in used:
        return name
    stem, ext = os.path.splitext(name)
    i = 2
    while f"{stem}({i}){ext}" in used:
        i += 1
    return f"{stem}({i}){ext}"


@app.post("/api/jobs")
async def create_job(request: Request,
                     type: str = Form(...),
                     params: str = Form("{}"),
                     files: list[UploadFile] = File(...),
                     identity: Identity = Depends(require_token)):
    t = TYPES_BY_KEY.get(type)
    if not t:
        raise HTTPException(400, "未知的转换类型")
    if not files or not files[0].filename:
        raise HTTPException(400, "请选择文件")

    # v0.6.3：磁盘配额检查 —— 超过配额时拒绝新任务并提示清理，
    # 避免长跑服务把磁盘写满（任务与产物此前只增不减）。
    if orchestrator.disk_quota_exceeded():
        used_gb = orchestrator.disk_usage_bytes() / (1024 ** 3)
        raise HTTPException(
            507,  # Insufficient Storage
            f"服务器存储空间不足（已用 {used_gb:.1f} GB），请清理历史任务后重试")

    file_list = [f for f in files if f.filename]
    # 扩展名前置校验：给出清晰错误，而不是让转换引擎在半路失败
    if t.accept:
        for f in file_list:
            ext = Path(f.filename or "").suffix.lower()
            if ext not in t.accept:
                raise HTTPException(
                    400,
                    f"{t.display} 不支持 {ext or '无扩展名'} 文件（支持: {' '.join(t.accept)}）")
    if len(file_list) > 1 and not t.multiple:
        raise HTTPException(400, f"{t.display} 只支持单个文件")
    if type == "mergePDF" and len(file_list) < 2:
        raise HTTPException(400, "合并 PDF 至少需要 2 个文件")

    try:
        params_dict = json.loads(params) if params else {}
    except json.JSONDecodeError:
        raise HTTPException(400, "参数格式错误")

    job_id = uuid.uuid4().hex
    job_dir = OUTPUT_DIR / job_id
    inputs_dir = job_dir / "inputs"
    inputs_dir.mkdir(parents=True, exist_ok=True)

    limit = UPLOAD_LIMIT_MB * 1024 * 1024
    total = 0
    saved: list[Path] = []
    names: list[str] = []
    used_names: set[str] = set()
    try:
        for f in file_list:
            safe = _unique_name(_sanitize(f.filename), used_names)
            used_names.add(safe)
            dest = inputs_dir / safe
            with dest.open("wb") as w:
                while chunk := await f.read(1024 * 1024):
                    # v0.6.1 修复：此处必须累加「本次块大小」len(chunk)。
                    # 原写法 `total += size` 累加的是文件的累计字节数，
                    # 使总量呈三角数增长——设置 100MB 上限时实际写入 14MB
                    # 就触发 413（单文件小于 1MB 时只有一个 chunk 不触发，
                    # 所以小文件测试无法暴露此问题）。
                    total += len(chunk)
                    if total > limit:
                        raise HTTPException(413, f"上传超过大小限制（{UPLOAD_LIMIT_MB} MB）")
                    w.write(chunk)
            saved.append(dest)
            names.append(safe)
    except HTTPException:
        # 超限时已写入的半截文件与 job 目录会变成永不回收的孤儿，
        # 这里一并清理，避免磁盘泄漏。
        shutil.rmtree(job_dir, ignore_errors=True)
        raise

    job = orchestrator.enqueue(type, t.display, names, params_dict, saved,
                             job_id=job_id, owner=identity.token_hash)
    return JSONResponse({"id": job.id, "status": job.status})


@app.post("/api/jobs/{job_id}/chain")
async def chain_job(job_id: str,
                    type: str = Form(...),
                    file: str = Form(...),
                    params: str = Form("{}"),
                    identity: Identity = Depends(require_token)):
    """链式处理：以某个任务的产物为输入，直接创建下一个转换任务。

    用户不需要「先下载、再上传」往返一次——产物已经在服务器上，
    直接把它复制进新任务的输入目录即可。

    - `type`：目标转换类型（必须是接受该产物扩展名的类型）
    - `file`：产物文件名（任务 outputs 里的 name）
    """
    t = TYPES_BY_KEY.get(type)
    if not t:
        raise HTTPException(400, "未知的转换类型")

    _owned_job(job_id, identity)
    src = orchestrator.job_output_file(job_id, file)
    if not src or not src.exists():
        raise HTTPException(404, "找不到该产物（可能已被清理）")

    ext = src.suffix.lower()
    if t.accept and ext not in t.accept:
        raise HTTPException(
            400, f"{t.display} 不支持 {ext or '无扩展名'} 文件（支持: {' '.join(t.accept)}）")

    if orchestrator.disk_quota_exceeded():
        used_gb = orchestrator.disk_usage_bytes() / (1024 ** 3)
        raise HTTPException(
            507, f"服务器存储空间不足（已用 {used_gb:.1f} GB），请清理历史任务后重试")

    try:
        params_dict = json.loads(params) if params else {}
    except json.JSONDecodeError:
        raise HTTPException(400, "参数格式错误")

    new_id = uuid.uuid4().hex
    inputs_dir = OUTPUT_DIR / new_id / "inputs"
    inputs_dir.mkdir(parents=True, exist_ok=True)
    dest = inputs_dir / src.name
    try:
        shutil.copy2(src, dest)
    except OSError as exc:
        shutil.rmtree(OUTPUT_DIR / new_id, ignore_errors=True)
        raise HTTPException(500, f"复制产物失败: {exc}") from exc

    job = orchestrator.enqueue(type, t.display, [dest.name], params_dict, [dest],
                             job_id=new_id, owner=identity.token_hash)
    return JSONResponse({"id": job.id, "status": job.status})


@app.get("/api/jobs")
async def list_jobs(identity: Identity = Depends(require_token)):
    return orchestrator.snapshot(identity.token_hash or None, identity.is_admin)


@app.get("/api/storage")
async def storage_status(identity: Identity = Depends(require_token)):
    """返回存储占用与配额状态。

    v0.6.3 新增：让运维/用户能直观看到服务器还剩多少空间，
    以及为什么新任务被拒绝（存储配额已满）。
    """
    used = orchestrator.disk_usage_bytes()
    return {
        "usedBytes": used,
        "usedGB": round(used / (1024 ** 3), 3),
        "quotaGB": MAX_DISK_GB,
        "exceeded": orchestrator.disk_quota_exceeded(),
        "jobCount": len(orchestrator.jobs),
        "ttlHours": JOB_TTL_HOURS,
    }


@app.get("/api/jobs/{job_id}")
async def get_job(job_id: str, identity: Identity = Depends(require_token)):
    job = _owned_job(job_id, identity)
    if not job:
        raise HTTPException(404, "任务不存在")
    return job.to_json()


@app.delete("/api/jobs/{job_id}")
async def delete_job(job_id: str, identity: Identity = Depends(require_token)):
    _owned_job(job_id, identity)
    orchestrator.remove(job_id)
    return {"ok": True}


@app.post("/api/jobs/clear-completed")
async def clear_completed(identity: Identity = Depends(require_token)):
    return {"removed": orchestrator.clear_completed(identity.token_hash or None, identity.is_admin)}


@app.post("/api/jobs/clear-all")
async def clear_all(identity: Identity = Depends(require_token)):
    return {"removed": orchestrator.clear_all(identity.token_hash or None, identity.is_admin)}


@app.post("/api/jobs/{job_id}/retry")
async def retry_job(job_id: str, identity: Identity = Depends(require_token)):
    _owned_job(job_id, identity)
    job = orchestrator.retry(job_id)
    if not job:
        raise HTTPException(404, "任务不存在")
    return {"id": job.id}


@app.get("/api/jobs/{job_id}/files/{name}/preview")
async def output_preview(job_id: str, name: str, page: int = 1,
                          identity: Identity = Depends(require_token)):
    """返回某个产物指定页的缩略图（PNG）。

    前端用它给任务产物显示缩略图——用户不必下载文件就能确认产物长什么样。
    缩略图通过 fetch + blob URL 加载（图片请求要带令牌头，不能直接进 <img src>）。
    """
    _owned_job(job_id, identity)
    path = orchestrator.job_output_file(job_id, name)
    if not path or not path.exists():
        raise HTTPException(404, "找不到该产物")
    if path.suffix.lower() != ".pdf":
        raise HTTPException(415, "只有 PDF 产物能生成缩略图")
    try:
        with fitz.open(path) as doc:
            if page < 1 or page > doc.page_count:
                raise HTTPException(404, "页码超出范围")
            pix = doc[page - 1].get_pixmap(dpi=72)
            png = pix.tobytes("png")
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001 —— 统一转成用户可读的错误
        raise HTTPException(500, f"生成缩略图失败: {exc}") from exc
    return Response(content=png, media_type="image/png",
                    headers={"Cache-Control": "private, max-age=60"})


@app.get("/api/jobs/{job_id}/files/{name}")
async def download(job_id: str, name: str, request: Request,
                   identity: Identity = Depends(require_token)):
    _owned_job(job_id, identity)
    path = orchestrator.job_output_file(job_id, name)
    if not path:
        raise HTTPException(404, "文件不存在或任务未完成")
    return FileResponse(path, filename=name)


@app.get("/api/jobs/{job_id}/files/{name}/ticketed")
async def download_ticketed(job_id: str, name: str,
                            identity: Identity = Depends(require_token)):
    """签发一次性下载票据。

    v0.6.3：前端的下载链接是普通 `<a href>`，**无法携带自定义请求头**——
    而访问令牌是通过 `X-Access-Token` 头传的。开启鉴权后下载会 401。

    这里签发一个短时效（默认 5 分钟）、绑定具体文件的一次性票据，
    前端用 `?ticket=xxx` 下载，避免把长期令牌写进 URL
    （URL 会进浏览器历史与 access log）。
    """
    _owned_job(job_id, identity)
    path = orchestrator.job_output_file(job_id, name)
    if not path:
        raise HTTPException(404, "文件不存在或任务未完成")

    ticket = secrets.token_urlsafe(24)
    DOWNLOAD_TICKETS[ticket] = {
        "path": str(path),
        "name": name,
        "owner": identity.token_hash,
        "expires": time.time() + DOWNLOAD_TICKET_TTL,
    }
    # 顺手清掉过期票据，避免字典无限增长
    now = time.time()
    for k in [k for k, v in DOWNLOAD_TICKETS.items() if v["expires"] < now]:
        DOWNLOAD_TICKETS.pop(k, None)

    return {"ticket": ticket, "expiresIn": DOWNLOAD_TICKET_TTL}


@app.get("/api/download/{ticket}")
async def download_by_ticket(ticket: str):
    """凭票据下载文件（无需令牌头）。"""
    entry = DOWNLOAD_TICKETS.pop(ticket, None)
    if not entry:
        raise HTTPException(404, "下载票据无效或已过期")
    if entry["expires"] < time.time():
        raise HTTPException(410, "下载票据已过期")

    path = Path(entry["path"])
    if not path.exists():
        raise HTTPException(404, "文件不存在")
    return FileResponse(path, filename=entry["name"])


# ── SSE 实时推送 ──

@app.get("/api/events")
async def events(request: Request, identity: Identity = Depends(require_token)):
    queue = orchestrator.subscribe(identity)

    async def gen():
        try:
            first = json.dumps(
                orchestrator.snapshot(identity.token_hash or None, identity.is_admin),
                ensure_ascii=False)
            yield f"data: {first}\n\n"
            while True:
                if await request.is_disconnected():
                    break
                try:
                    snapshot = await asyncio.wait_for(queue.get(), timeout=15)
                    yield f"data: {snapshot}\n\n"
                except asyncio.TimeoutError:
                    yield ": heartbeat\n\n"  # 保活
        finally:
            orchestrator.unsubscribe(queue)

    return StreamingResponse(gen(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache",
                                      "X-Accel-Buffering": "no"})


# ── 静态页面 ──

app.mount("/static", StaticFiles(directory=WEB_DIR / "static"), name="static")

# 语言包目录额外挂载到 /lang：页面从 / 打开时，相对路径 lang/index.js 才不会 404
# （从 /static/index.html 或本地 file:// 打开时仍走 /static/lang/，两条路径都可用）
app.mount("/lang", StaticFiles(directory=WEB_DIR / "static" / "lang"), name="lang")


# ── 安全响应头（v0.6.3）──
#
# 前端把 DeepSeek API Key 存在 localStorage 里，理论上任何 XSS 都能读走。
# CSP 是最有效的缓解手段：它限制脚本只能来自同源，
# 即便页面里被注入了 HTML，也无法执行外部脚本把 Key 发走。

CSP = "; ".join([
    "default-src 'self'",
    # 页面里只有内联 <script>（前端是单文件），所以需要 unsafe-inline；
    # 但仍然禁止外部脚本与 eval，挡住大部分注入手法
    "script-src 'self' 'unsafe-inline'",
    "style-src 'self' 'unsafe-inline'",
    # blob: 用于产物缩略图——图片请求要带 X-Access-Token 头，
    # 不能直接写进 <img src>，只能由前端 fetch 后转成 blob URL
    "img-src 'self' data: blob:",
    "font-src 'self' data:",
    # 前端不连任何外部服务（AI 请求由服务端代发）
    "connect-src 'self'",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    # 禁止被嵌进 iframe（点击劫持）
    "frame-ancestors 'none'",
])


@app.middleware("http")
async def security_headers(request: Request, call_next):
    """为所有响应添加安全头。"""
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    response.headers.setdefault("Content-Security-Policy", CSP)
    return response


@app.get("/")
async def index():
    return FileResponse(WEB_DIR / "static" / "index.html")


# PWA：sw.js 必须从根作用域提供（/static/sw.js 的作用域只有 /static/*，
# 无法控制页面本身）；manifest 同样放根路径。
@app.get("/sw.js")
async def service_worker():
    return FileResponse(WEB_DIR / "static" / "sw.js",
                        media_type="application/javascript",
                        headers={"Service-Worker-Allowed": "/"})


# manifest 的多语言文案（键与语言包一致；缺失时回退 manifest.webmanifest 的默认值）
_MANIFEST_LOCALES: dict[str, dict[str, str]] = {}
_manifest_locales_loaded = False


def _load_manifest_locales() -> dict[str, dict[str, str]]:
    global _manifest_locales_loaded
    if not _manifest_locales_loaded:
        _manifest_locales_loaded = True
        path = WEB_DIR / "static" / "lang" / "manifest.json"
        try:
            _MANIFEST_LOCALES.update(json.loads(path.read_text("utf-8")))
        except (OSError, ValueError):
            pass
    return _MANIFEST_LOCALES


@app.get("/manifest.webmanifest")
async def webmanifest(lang: str = "zh-CN"):
    """返回 Web App Manifest。

    `lang` 查询参数让 PWA 安装名、描述与界面语言一致（前端会带上当前语言）；
    不带参数时行为与原来完全一致（zh-CN）。
    """
    data = json.loads((WEB_DIR / "static" / "manifest.webmanifest").read_text("utf-8"))
    locale = _load_manifest_locales().get(lang)
    if locale:
        data.update(locale)
        data["lang"] = lang
    return JSONResponse(data, media_type="application/manifest+json")
