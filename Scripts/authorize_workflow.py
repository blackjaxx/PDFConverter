#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""完成 workflow scope 授权，并自动把 release.yml 推上去。

流程（GitHub OAuth 设备流）：
1. POST https://github.com/login/device/code      → 拿到 user_code + device_code
2. 用户在浏览器打开 https://github.com/login/device 输入 user_code 并确认授权
3. POST https://github.com/login/oauth/access_token → 轮询直到拿到 token
4. 校验 token 是否真的带上了 workflow scope
5. 用新 token 把 .github/workflows/release.yml 推上去（走 Scripts/push_via_api.py）

**为什么是「并行双通道」**：本机出口代理对 github.com 的 CONNECT 时通时断
（502 Bad Gateway / 超时），但 api.github.com 稳定可用。实测同一天内
同一个端点「两次失败、第三次成功」。所以：

- **通道 A**：本脚本自己发的设备码（client_id = GitHub CLI 公开 client id）
- **通道 B**：备用设备码——只有在 A 通道连续多轮拿不到 token 时才去申请，
  申请到就打印出来，用户多授权一个码即可（15 分钟有效期，够用）
- 两条通道**各自独立截止时间**（以各自签发时刻 +15 分钟为准），
  谁先拿到 token 就用谁，另一条立即作废

用法：
    python3 Scripts/authorize_workflow.py                    # 完整流程
    python3 Scripts/authorize_workflow.py --code-only        # 只申请并打印设备码
    python3 Scripts/authorize_workflow.py --device-code XXX  # 用已有 device_code 轮询
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CLIENT_ID = "Iv1.e7b89e013f801f03"          # gh 2.92.0 内嵌的 OAuth client_id
# 注意：老 client_id Iv1.b507a08c87ecfe98 会签发 ghu_(App 型) token，scope 全空、推不了 workflow
SCOPES = "repo gist read:org workflow"
DEVICE_URL = "https://github.com/login/device/code"
TOKEN_URL = "https://github.com/login/oauth/access_token"
VERIFY_URL = "https://github.com/login/device"
REPO = "blackjaxx/PDFConverter"

CODE_TTL = 900          # 设备码有效期：15 分钟
REQ_TIMEOUT = 12        # 单次请求超时（秒）——代理抽风时别等太久
POLL_INTERVAL = 5      # 轮询间隔（秒）


def log(message: str) -> None:
    """带时间戳打印，方便在后台日志里定位。"""
    print(f"[{time.strftime('%H:%M:%S')}] {message}", flush=True)


def post_form(url: str, data: dict, timeout: int = REQ_TIMEOUT) -> tuple[int, str]:
    """POST 一个表单，返回 (HTTP 状态码, 响应体)。状态码 0 表示网络层失败。"""
    body = "&".join(f"{k}={urllib.parse.quote(str(v))}" for k, v in data.items())
    request = urllib.request.Request(
        url, data=body.encode(), method="POST",
        headers={
            "Accept": "application/json",
            "User-Agent": "GitHub CLI",
            "Content-Type": "application/x-www-form-urlencoded",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")
    except Exception as exc:  # 网络层异常（代理 502 / 超时）
        return 0, f"{type(exc).__name__}: {exc}"


def request_device_code(scope: str = SCOPES, max_tries: int = 40,
                        delay: float = 5.0) -> dict:
    """反复尝试拿到设备码，直到代理放行一次。"""
    log(f"申请设备码（最多 {max_tries} 次，间隔 {delay:.0f}s）…")
    for attempt in range(1, max_tries + 1):
        status, text = post_form(DEVICE_URL, {"client_id": CLIENT_ID, "scope": scope})
        if status == 200:
            try:
                payload = json.loads(text)
            except json.JSONDecodeError:
                payload = {}
            if payload.get("device_code"):
                log(f"✅ 第 {attempt} 次尝试成功")
                return payload
        log(f"  [{attempt}] HTTP {status or '网络失败'}")
        time.sleep(delay)
    raise RuntimeError("多次重试仍拿不到设备码——代理对 github.com 完全不通")


# 供 A 通道线程更新「连续失败次数」用（主线程据此决定是否申请备用码）
STATS = {"failures": 0}


def poll_for_token(device_code: str, deadline: float, lane: str) -> str:
    """轮询直到用户完成授权，或超过本通道的截止时间。"""
    while time.time() < deadline:
        status, text = post_form(TOKEN_URL, {
            "client_id": CLIENT_ID,
            "device_code": device_code,
            "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
        })
        if status == 200:
            try:
                payload = json.loads(text)
            except json.JSONDecodeError:
                time.sleep(POLL_INTERVAL)
                continue
            token = payload.get("access_token")
            if token:
                log(f"✅ [{lane}] 已获得新 token")
                return token
            error = payload.get("error", "")
            if error == "authorization_pending":
                pass
            elif error == "slow_down":
                time.sleep(POLL_INTERVAL * 2)
            elif error == "expired_token":
                raise RuntimeError(f"[{lane}] 设备码已过期")
            else:
                raise RuntimeError(f"[{lane}] 授权错误：{error} {payload.get('error_description', '')}")
        elif status == 0:
            STATS["failures"] += 1
        else:
            STATS["failures"] = 0
            log(f"⚠ [{lane}] 轮询返回 HTTP {status}")
        time.sleep(POLL_INTERVAL)
    raise RuntimeError(f"[{lane}] 等待授权超时")


def verify_scope(token: str) -> bool:
    """确认新 token 确实带上了 workflow scope。"""
    request = urllib.request.Request("https://api.github.com/user")
    request.add_header("Authorization", f"Bearer {token}")
    request.add_header("Accept", "application/vnd.github+json")
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            scopes = response.headers.get("X-OAuth-Scopes", "")
    except urllib.error.HTTPError as exc:
        log(f"⚠ 校验 scope 失败：HTTP {exc.code}")
        return False
    log(f"新 token 的 scope：{scopes}")
    return "workflow" in scopes


def save_token(token: str) -> bool:
    """把 token 写回 macOS 钥匙串的 github.com 条目。"""
    result = subprocess.run(
        ["security", "add-generic-password",
         "-U", "-s", "github.com", "-a", "blackjaxx",
         "-w", token],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        log(f"⚠ 写回钥匙串失败：{result.stderr.strip()}")
        return False
    log("✅ token 已写回钥匙串")
    return True


def push_workflow(token: str) -> int:
    """调用推送脚本，把 release.yml 送上去。"""
    helper = REPO_ROOT / "Scripts" / "push_via_api.py"
    log("→ 推送 .github/workflows/release.yml …")
    env = dict(os.environ, GH_TOKEN=token)
    result = subprocess.run([sys.executable, str(helper), "master", "master"],
                            cwd=REPO_ROOT, env=env)
    return result.returncode


def banner(code: str, lane: str) -> None:
    log("")
    log("=" * 56)
    log(f"  [{lane}] 设备码：{code}")
    log(f"  打开：{VERIFY_URL}")
    log("=" * 56)
    log("")


def main() -> int:
    parser = argparse.ArgumentParser(description="完成 workflow scope 授权并推送 workflow 文件")
    parser.add_argument("--code-only", action="store_true", help="只申请并打印设备码")
    parser.add_argument("--device-code", default="", help="用已有的 device_code 直接轮询")
    parser.add_argument("--user-code", default="", help="配合 --device-code 使用的用户码")
    parser.add_argument("--backup-after", type=int, default=8,
                        help="A 通道连续失败多少次后去申请备用设备码")
    args = parser.parse_args()

    # ---- 通道 A：主通道 --------------------------------------------------
    if args.device_code:
        lane_a = {"device_code": args.device_code, "user_code": args.user_code,
                  "deadline": time.time() + CODE_TTL}
    else:
        payload = request_device_code()
        lane_a = {"device_code": payload["device_code"],
                  "user_code": payload.get("user_code", ""),
                  "deadline": time.time() + CODE_TTL}
    banner(lane_a["user_code"], "A")

    if args.code_only:
        return 0

    # ---- 两条通道并行轮询 ------------------------------------------------
    result: dict[str, str] = {}
    errors: dict[str, str] = {}
    lock = threading.Lock()

    def run_lane(name: str, code: str, deadline: float) -> None:
        try:
            token = poll_for_token(code, deadline, name)
            with lock:
                if "token" not in result:
                    result["token"] = token
                    result["lane"] = name
        except Exception as exc:
            with lock:
                errors[name] = str(exc)

    thread_a = threading.Thread(target=run_lane,
                                args=("A", lane_a["device_code"], lane_a["deadline"]),
                                daemon=True)
    thread_a.start()

    # ---- 通道 B：备用通道（按需启动）--------------------------------------
    lane_b: dict | None = None
    thread_b: threading.Thread | None = None

    while thread_a.is_alive():
        time.sleep(3)
        if "token" in result or errors.get("A"):
            break
        if lane_b is None:
            # A 通道还在轮询，但连续失败太多次 → 申请备用码
            failures = STATS["failures"]
            if failures >= args.backup_after:
                log("A 通道连续受阻，去申请备用设备码…")
                try:
                    payload_b = request_device_code()
                    lane_b = {"device_code": payload_b["device_code"],
                              "user_code": payload_b.get("user_code", ""),
                              "deadline": time.time() + CODE_TTL}
                    banner(lane_b["user_code"], "B")
                    thread_b = threading.Thread(
                        target=run_lane,
                        args=("B", lane_b["device_code"], lane_b["deadline"]),
                        daemon=True)
                    thread_b.start()
                except Exception as exc:
                    log(f"⚠ 备用码申请失败：{exc}")

    if thread_b is not None:
        thread_b.join(timeout=5)

    if "token" not in result:
        for name, message in errors.items():
            log(f"❌ 通道 {name} 失败：{message}")
        log("❌ 两条通道都没拿到 token")
        return 1

    token = result["token"]
    log(f"使用通道 {result.get('lane')} 的 token")

    if not verify_scope(token):
        log("❌ 新 token 仍缺 workflow scope，无法推送 workflow 文件")
        return 1
    save_token(token)

    code = push_workflow(token)
    if code == 0:
        log("✅ release.yml 已推送，CI 版本接管发版后处理")
        return 0
    log(f"⚠ 推送返回退出码 {code}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
