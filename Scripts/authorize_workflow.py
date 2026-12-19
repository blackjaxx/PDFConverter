#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""完成 workflow scope 授权，并自动把 release.yml 推上去。

流程（GitHub OAuth 设备流）：
1. POST https://github.com/login/device/code      → 拿到 user_code + device_code
2. 用户在浏览器打开 https://github.com/login/device 输入 user_code 并确认授权
3. POST https://github.com/login/oauth/access_token → 轮询直到拿到 token
4. 把 token 写回 macOS 钥匙串（github.com 的密码项），这样 gh 与
   Scripts/push_via_api.py 都会用新 token
5. 调用 Scripts/push_via_api.py 把 .github/workflows/release.yml 推上去

**为什么要重试**：本机出口代理对 github.com 的 CONNECT 时通时断
（502 Bad Gateway），但 api.github.com 稳定可用。设备码端点只需要
POST 成功一次，轮询端点更是可以一直重试——所以全程带退避重试，
等代理放行就自动完成。

用法：
    python3 Scripts/authorize_workflow.py            # 完整流程
    python3 Scripts/authorize_workflow.py --code-only  # 只拿设备码并打印
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CLIENT_ID = "Iv1.b507a08c87ecfe98"          # GitHub CLI 的公开 OAuth client_id
SCOPES = "repo gist read:org workflow"
DEVICE_URL = "https://github.com/login/device/code"
TOKEN_URL = "https://github.com/login/oauth/access_token"
VERIFY_URL = "https://github.com/login/device"
REPO = "blackjaxx/PDFConverter"


def post_form(url: str, data: dict, timeout: int = 20) -> tuple[int, str]:
    """POST 一个表单，返回 (HTTP 状态码, 响应体)。"""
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


def fetch_device_code(max_tries: int = 60, delay: float = 5.0) -> dict:
    """反复尝试拿到设备码，直到代理放行一次。"""
    print(f"正在请求设备码（最多 {max_tries} 次，间隔 {delay:.0f}s）…")
    for attempt in range(1, max_tries + 1):
        status, text = post_form(DEVICE_URL, {
            "client_id": CLIENT_ID,
            "scope": SCOPES,
        })
        if status == 200:
            try:
                payload = json.loads(text)
            except json.JSONDecodeError:
                payload = {}
            if payload.get("device_code"):
                print(f"  ✅ 第 {attempt} 次尝试成功")
                return payload
        if attempt % 10 == 0 or attempt == 1:
            print(f"  [{attempt}] HTTP {status or '网络失败'}，继续…")
        time.sleep(delay)
    raise SystemExit("❌ 多次重试仍拿不到设备码——代理对 github.com 完全不通")


def poll_for_token(device_code: str, interval: int = 5, timeout: int = 900) -> str:
    """轮询直到用户完成授权。"""
    deadline = time.time() + timeout
    print(f"\n请在浏览器打开：{VERIFY_URL}")
    print("输入下面的设备码并确认授权：")
    print()
    print(f"    {device_code}\n")
    print(f"（授权页面上填的是上面这串码；本脚本每 {interval}s 自动轮询一次）\n")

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
                continue
            token = payload.get("access_token")
            if token:
                print("✅ 已获得新 token")
                return token
            error = payload.get("error", "")
            if error == "authorization_pending":
                pass
            elif error == "slow_down":
                interval += 5
            else:
                print(f"⚠ 授权返回错误：{error} {payload.get('error_description', '')}")
                raise SystemExit(1)
        elif status == 0:
            # 代理抽风——继续重试，反正 token 有效期有 15 分钟
            pass
        time.sleep(interval)

    raise SystemExit("❌ 等待授权超时（15 分钟）")


def save_token(token: str) -> bool:
    """把 token 写回 macOS 钥匙串的 github.com 条目。"""
    result = subprocess.run(
        ["security", "add-generic-password",
         "-U", "-s", "github.com", "-a", "blackjaxx",
         "-w", token],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        print(f"⚠ 写回钥匙串失败：{result.stderr.strip()}")
        return False
    print("✅ token 已写回钥匙串")
    return True


def verify_scope(token: str) -> bool:
    """确认新 token 确实带上了 workflow scope。"""
    request = urllib.request.Request("https://api.github.com/user")
    request.add_header("Authorization", f"Bearer {token}")
    request.add_header("Accept", "application/vnd.github+json")
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            scopes = response.headers.get("X-OAuth-Scopes", "")
    except urllib.error.HTTPError as exc:
        print(f"⚠ 校验 scope 失败：{exc.code}")
        return False
    print(f"当前 scope：{scopes}")
    return "workflow" in scopes


def push_workflow() -> int:
    """调用推送脚本，把 release.yml 送上去。"""
    helper = REPO_ROOT / "Scripts" / "push_via_api.py"
    print("\n→ 推送 .github/workflows/release.yml …")
    result = subprocess.run([sys.executable, str(helper), "master", "master"],
                            cwd=REPO_ROOT)
    return result.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description="完成 workflow scope 授权并推送 workflow 文件")
    parser.add_argument("--code-only", action="store_true", help="只打印设备码，不轮询")
    parser.add_argument("--max-tries", type=int, default=60, help="请求设备码的最大重试次数")
    args = parser.parse_args()

    payload = fetch_device_code(max_tries=args.max_tries)
    code = payload.get("user_code", "")
    print()
    print("=" * 56)
    print(f"  设备码：{code}")
    print(f"  打开：{VERIFY_URL}")
    print("=" * 56)
    print()

    if args.code_only:
        return 0

    token = poll_for_token(payload["device_code"])

    if not verify_scope(token):
        print("⚠ 新 token 仍缺 workflow scope")
        return 1
    save_token(token)

    code = push_workflow()
    if code == 0:
        print("\n✅ release.yml 已推送，CI 版本接管发版后处理")
        return 0
    print(f"\n⚠ 推送返回退出码 {code}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
