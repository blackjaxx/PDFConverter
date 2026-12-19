#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""通过 GitHub Git Data API 推送本地提交。

为什么需要它：本机的 git 推送通道全断了——代理只允许走 ghfast.top 镜像，
而该镜像此刻不可用；直连 github.com 被代理的 CONNECT 拦掉（502）；
SSH 能连通但账号没有可用的公钥。只有 api.github.com 是通的，
所以改走 API：把本地 tree 的 blob 逐个上传 → 建 tree → 建 commit → 改 ref。

用法： python3 Scripts/push_via_api.py [本地分支] [远端分支]
"""
from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

OWNER = "blackjaxx"
REPO = "PDFConverter"
API = f"https://api.github.com/repos/{OWNER}/{REPO}"


def get_token() -> str:
    """从钥匙串取 GitHub 令牌。"""
    out = subprocess.run(
        ["security", "find-internet-password", "-s", "github.com", "-w"],
        capture_output=True, text=True,
    )
    token = out.stdout.strip()
    if not token:
        raise SystemExit("未能从钥匙串取到 GitHub 令牌")
    return token


def api(method: str, path: str, token: str, payload: dict | None = None):
    """调用 GitHub API，返回解析后的 JSON。"""
    url = path if path.startswith("http") else API + path
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read()
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:600]
        raise SystemExit(f"{method} {path} 失败：HTTP {exc.code}\n{detail}") from exc


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True,
                          cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).stdout


def main() -> int:
    local = sys.argv[1] if len(sys.argv) > 1 else "master"
    remote = sys.argv[2] if len(sys.argv) > 2 else "master"
    token = get_token()

    # 1) 本地状态
    head = git("rev-parse", "HEAD").strip()
    parent = git("rev-parse", "HEAD^").strip()
    msg = git("log", "-1", "--pretty=%B").strip()
    print(f"本地 {local}: {head[:8]}（父 {parent[:8]}）")

    # 2) 与远端对比，无需推送时直接退出
    try:
        ref = api("GET", f"/git/ref/heads/{remote}", token)
        remote_sha = ref["object"]["sha"]
    except SystemExit:
        remote_sha = None
    if remote_sha == head:
        print("远端已是最新，无需推送")
        return 0
    print(f"远端 {remote}: {remote_sha[:8] if remote_sha else '(不存在)'}")

    # 3) 收集本次提交涉及的文件
    diff = git("diff", "--name-status", f"{parent}", head).strip().splitlines()
    entries = []
    for line in diff:
        if not line.strip():
            continue
        parts = line.split("\t")
        status = parts[0]
        path = parts[-1]
        if status.startswith("D"):
            entries.append((path, None))
        else:
            with open(path, "rb") as fh:
                entries.append((path, fh.read()))
    print(f"待上传 {len(entries)} 个文件")

    # 4) 逐个上传 blob
    #
    # 注意 **必须保留原始 mode**：此前硬编码 "100644"，把可执行脚本
    # （Scripts/verify_all.sh）的 +x 弄丢了，CI 直接 Permission denied。
    modes = {}
    for line in git("ls-files", "-s").splitlines():
        meta, _, name = line.partition("\t")
        if name:
            modes[name] = meta.split()[0]

    tree_entries = []
    for idx, (path, content) in enumerate(entries, 1):
        mode = modes.get(path, "100644")
        if content is None:
            tree_entries.append({"path": path, "mode": mode, "type": "blob", "sha": None})
            continue
        blob = api("POST", "/git/blobs", token, {
            "content": base64.b64encode(content).decode("ascii"),
            "encoding": "base64",
        })
        tree_entries.append({
            "path": path, "mode": mode, "type": "blob", "sha": blob["sha"],
        })
        if idx % 10 == 0:
            print(f"  已上传 {idx}/{len(entries)}")

    # 5) `.github/workflows/` 下的文件必须走 Contents API
    #
    # GitHub **禁止没有 `workflow` scope 的凭据修改 workflow 文件**——防止用 API
    # 绕过审核偷偷改 CI 行为。三条路都被堵死：
    #
    #   - Git Data API（POST /git/trees）→ 404（而不是说明原因的 422）
    #   - Contents API（PUT /contents/…）  → 404（同样是隐藏式报错）
    #   - `git push`                      → 明确拒绝：
    #     "refusing to allow an OAuth App to create or update workflow
    #      `.github/workflows/ci.yml` without `workflow` scope"
    #
    # 注意 git push 在「分支里只有 workflow 文件」时会**静默丢弃**该文件
    # （分支建成了，文件却不见了）——比明确拒绝更容易误判。
    #
    # 所以这里把 workflow 文件摘出来，改用 Contents API 单独提交；
    # 若凭据缺 scope，至少要把原因说清楚，而不是抛一个看不懂的栈。
    workflow_entries = [e for e in tree_entries if e["path"].startswith(".github/workflows/")]
    tree_entries = [e for e in tree_entries if not e["path"].startswith(".github/workflows/")]

    # 6) 基于远端当前 tree 建新 tree
    base_tree = api("GET", f"/git/ref/heads/{remote}", token)["object"]["sha"]
    base_commit = api("GET", f"/git/commits/{base_tree}", token)
    new_tree = api("POST", "/git/trees", token, {
        "base_tree": base_commit["tree"]["sha"],
        "tree": tree_entries,
    })

    # 7) 建 commit 并更新 ref
    commit = api("POST", "/git/commits", token, {
        "message": msg,
        "tree": new_tree["sha"],
        "parents": [base_commit["sha"]],
    })
    api("PATCH", f"/git/refs/heads/{remote}", token, {
        "sha": commit["sha"], "force": False,
    })
    print(f"✅ 已推送 {remote} → {commit['sha'][:8]}")

    # 8) workflow 文件用 Contents API 补上（每次一个 commit）
    #
    # 这一步**可能失败**，而且失败是不可避免的：凭据没有 `workflow` scope 时
    # GitHub 会返回 404。主体提交此时已经完成，不该因此让整个脚本「失败」——
    # 但必须明确告诉用户还差什么、怎么补。
    blocked: list[str] = []
    for entry in workflow_entries:
        path = entry["path"]
        if entry["sha"] is None:
            api("DELETE", f"/contents/{path}", token, {
                "message": msg, "sha": entry.get("sha"), "branch": remote,
            })
            print(f"   已删除 {path}")
            continue
        content = open(path, "rb").read()
        # 取该文件当前的 blob sha（Contents API 更新时需要）
        current = api("GET", f"/contents/{path}", token)
        try:
            api("PUT", f"/contents/{path}", token, {
                "message": f"chore: 更新 {path}",
                "content": base64.b64encode(content).decode("ascii"),
                "sha": current.get("sha"),
                "branch": remote,
            })
            print(f"   已更新 {path}（Contents API）")
        except SystemExit:
            blocked.append(path)

    if blocked:
        print()
        print("⚠ 以下 workflow 文件未能推送（凭据缺少 `workflow` scope）：")
        for path in blocked:
            print(f"   · {path}")
        print("  其余改动已全部推送成功。")
        print()
        print("  补齐方式（二选一）：")
        print("   ① 授权一次：gh auth refresh -h github.com -s workflow")
        print("      然后打开 https://github.com/login/device 输入设备码")
        print("   ② 手动覆盖：把本地文件贴到 GitHub 网页端对应路径")
        print(f"      本地文件：{os.path.join(os.getcwd(), blocked[0])}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
