#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""通过 GitHub Git Data API 推送本地提交。

为什么需要它：本机的 git 推送通道不稳——代理只允许走 ghfast.top 镜像，
而该镜像此刻不可用；直连 github.com 被代理的 CONNECT 拦掉（502）；
SSH 能连通但账号没有可用的公钥。只有 api.github.com 是通的，
所以改走 API：把本地 tree 的 blob 逐个上传 → 建 tree → 建 commit → 改 ref。

用法： python3 Scripts/push_via_api.py [本地分支] [远端分支]

## 推送范围是「远端 tree ↔ 本地 HEAD tree」的差集

不是「最近一个提交的 diff」。原因：本地与远端的历史因为「用 API 重建 commit」
而 SHA 不同（内容一致但父子关系断了），按单个提交算差集，
在本地攒了多个提交时会漏掉前面的。

按 tree 比对则与提交结构无关：
- 两边 blob SHA 相同 → 跳过，不重复上传
- 本地有、远端没有 / 内容不同 → 上传
- 远端有、本地没有 → 删除

（Git 的 blob SHA 与 GitHub 的一致，所以可以直接比。）

## `.github/workflows/` 下的文件推不上去

GitHub **禁止没有 `workflow` scope 的凭据修改 workflow 文件**：
- Git Data API（POST /git/trees）→ 404（而不是说明原因的 422）
- Contents API（PUT /contents/…）  → 404（同样是隐藏式报错）
- `git push`                      → 明确拒绝：
  "refusing to allow an OAuth App to create or update workflow … without workflow scope"

而且 `git push` 时如果分支里**只有** workflow 文件，GitHub 会**静默丢弃**该文件
（分支建成了，文件却不见了）——比明确拒绝更容易误判。

因此这里把 workflow 文件摘出来单独处理，并明确告知还差什么、怎么补。
退出码：0 = 全部推成功；2 = 主体已推送，但有 workflow 文件未推送。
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
WORKFLOW_PREFIX = ".github/workflows/"
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_token() -> str:
    """从钥匙串取 GitHub 令牌（也支持环境变量优先）。"""
    for var in ("GITHUB_TOKEN", "GH_TOKEN", "PDFCONV_GH_TOKEN"):
        value = os.environ.get(var, "").strip()
        if value:
            return value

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


def api_optional(method: str, path: str, token: str):
    """调用 GitHub API，但把 404 当成「不存在」返回 None。

    用于「文件可能还没有」的场景：新建 workflow 文件时先 GET 会 404，
    若不区分，就会被误报成「凭据缺 workflow scope」。
    """
    try:
        return api(method, path, token)
    except SystemExit as exc:
        if "HTTP 404" in str(exc):
            return None
        raise


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], capture_output=True, text=True, cwd=REPO_ROOT
    ).stdout


def local_tree() -> dict[str, tuple[str, str]]:
    """本地 HEAD 的 tree：{路径: (mode, blob sha)}。

    用 `git ls-tree` 而不是读工作区文件——保证推上去的是**已提交**的内容，
    不会把还没 commit 的改动混进去。
    """
    result: dict[str, tuple[str, str]] = {}
    for line in git("ls-tree", "-r", "HEAD").strip().splitlines():
        if not line.strip():
            continue
        meta, path = line.split("\t", 1)
        mode, _kind, sha = meta.split()
        result[path] = (mode, sha)
    return result


def remote_tree(tree_sha: str, token: str) -> dict[str, tuple[str, str]]:
    """远端 tree：{路径: (mode, blob sha)}。"""
    payload = api("GET", f"/git/trees/{tree_sha}?recursive=1", token)
    result: dict[str, tuple[str, str]] = {}
    for item in payload.get("tree", []):
        if item.get("type") != "blob":
            continue
        result[item["path"]] = (item["mode"], item["sha"])
    return result


def blob_bytes(sha: str) -> bytes:
    """取出某个 blob 的原始字节。"""
    return subprocess.run(
        ["git", "cat-file", "blob", sha], capture_output=True, cwd=REPO_ROOT
    ).stdout


def main() -> int:
    local = sys.argv[1] if len(sys.argv) > 1 else "master"
    remote = sys.argv[2] if len(sys.argv) > 2 else "master"
    token = get_token()

    head = git("rev-parse", "HEAD").strip()
    msg = git("log", "-1", "--pretty=%B").strip()
    print(f"本地 {local}: {head[:8]}")

    # 1) 远端当前状态
    try:
        ref = api("GET", f"/git/ref/heads/{remote}", token)
        remote_sha = ref["object"]["sha"]
    except SystemExit:
        remote_sha = None
    if remote_sha == head:
        print("远端已是最新，无需推送")
        return 0
    print(f"远端 {remote}: {remote_sha[:8] if remote_sha else '(不存在)'}")

    # 2) 两边的 tree 做差集
    local_files = local_tree()
    remote_commit = None
    if remote_sha:
        remote_commit = api("GET", f"/git/commits/{remote_sha}", token)
        remote_files = remote_tree(remote_commit["tree"]["sha"], token)
    else:
        remote_files = {}

    changed: list[tuple[str, str, bytes | None]] = []
    for path, (mode, sha) in local_files.items():
        if remote_files.get(path) == (mode, sha):
            continue
        changed.append((path, mode, blob_bytes(sha)))
    for path, (mode, _sha) in remote_files.items():
        if path not in local_files:
            changed.append((path, mode, None))

    if not changed:
        print("内容无差异，无需推送")
        return 0
    print(f"待上传 {len(changed)} 个文件")

    # 3) workflow 文件摘出来，稍后单独处理
    normal = [c for c in changed if not c[0].startswith(WORKFLOW_PREFIX)]
    workflows = [c for c in changed if c[0].startswith(WORKFLOW_PREFIX)]

    # 4) workflow 文件**先**用 Contents API 推上去（每次一个 commit）
    #
    # 这一步**可能失败**：凭据没有 `workflow` scope 时 GitHub 返回 404。
    # 主体提交此时还没做，不该因此让整个脚本「失败」——
    # 但必须明确告诉用户还差什么、怎么补。
    #
    # **顺序很关键**：Contents API 每次提交一个 commit，远端 head 会往前走。
    # 若先建主体 commit 再推 workflow，主体 commit 的树里 workflow 文件还是**旧的**，
    # CI 会在那个自相矛盾的中间态上跑，校验脚本可能因此误报——
    # 实际踩过一次：主体提交先落地、workflow 清理后落地，
    # 中间那次 CI 红了，而最终状态完全正确。
    # 先推 workflow，中间态就自洽了，两次 CI 都是绿的。
    blocked: list[str] = []
    for path, _mode, content in workflows:
        if content is None:
            api("DELETE", f"/contents/{path}", token, {
                "message": msg, "sha": None, "branch": remote,
            })
            print(f"   已删除 {path}")
            continue
        current = api_optional("GET", f"/contents/{path}", token)
        payload: dict = {
            "message": f"chore: 更新 {path}",
            "content": base64.b64encode(content).decode("ascii"),
            "branch": remote,
        }
        if current:
            # 已存在的文件必须带 sha（GitHub 用它做乐观锁）
            payload["sha"] = current.get("sha")
        try:
            api("PUT", f"/contents/{path}", token, payload)
            print(f"   已更新 {path}（Contents API）")
        except SystemExit:
            blocked.append(path)

    # 5) 重新取远端 head —— 上面那几步已经把它往前推了
    if remote_sha:
        ref = api("GET", f"/git/refs/heads/{remote}", token)
        remote_sha = ref["object"]["sha"]
        remote_commit = api("GET", f"/git/commits/{remote_sha}", token)

    # 6) 上传 blob
    tree_entries = []
    for idx, (path, mode, content) in enumerate(normal, 1):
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
            print(f"  已上传 {idx}/{len(normal)}")

    # 7) 建 tree + commit + 改 ref
    #
    # 注意：**只有 workflow 文件变动时，`normal` 是空的**，此时不能去建 tree——
    # GitHub 会拒绝空数组，报 422 "Invalid tree info"（报错完全指不到
    # 「数组是空的」这件事上）。这种情况直接跳过，让 Contents API 自己建 commit。
    if normal:
        payload: dict = {"tree": tree_entries}
        if remote_commit:
            payload["base_tree"] = remote_commit["tree"]["sha"]
        new_tree = api("POST", "/git/trees", token, payload)

        parents = [remote_sha] if remote_sha else []
        commit = api("POST", "/git/commits", token, {
            "message": msg,
            "tree": new_tree["sha"],
            "parents": parents,
        })
        api("PATCH", f"/git/refs/heads/{remote}", token, {
            "sha": commit["sha"], "force": False,
        })
        print(f"✅ 已推送 {remote} → {commit['sha'][:8]}")
    else:
        print("（仅 workflow 文件有改动，跳过 tree/commit —— 由 Contents API 直接提交）")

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
        print(f"      本地文件：{os.path.join(REPO_ROOT, blocked[0])}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
