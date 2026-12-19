#!/usr/bin/env python3
"""发版后处理：补 SHA256SUMS、更新 Homebrew cask。

## 为什么需要这个脚本

发版流程原本设想由 CI 在 `.github/workflows/release.yml` 里自动做三件事：

1. 打包 DMG 时生成 `SHA256SUMS` 并作为 Release 资产上传
2. 用真实校验和更新 `Casks/pdfconverter.rb`
3. 可选的 Apple 公证

但 **GitHub 禁止没有 `workflow` scope 的凭据修改 `.github/workflows/` 下的文件**——
不管是走 Git Data API、Contents API，还是 `git push`（后者会**静默丢弃** workflow 文件：
分支建成了，文件却不见了）。

这条限制不该成为发版链的瓶颈。Release 资产和 `Casks/` 都不受该限制，
所以把「发版之后」的部分拆出来，用本地脚本完成：

```bash
# 等 CI 发版完成后，一条命令补齐校验和与 cask
python3 Scripts/post_release.py --tag v0.6.1
```

等 `workflow` scope 授权到位后，CI 版本可以接管这件事，本脚本退化为
「CI 失败时的兜底」。

## 做什么

1. 下载指定 tag 的 Release 资产里的 DMG，计算 SHA-256
2. 生成 `SHA256SUMS`（`sha256sum` 兼容格式）并上传为 Release 资产
   —— 用户可以 `shasum -a 256 -c SHA256SUMS` 校验下载完整性
3. 更新 `Casks/pdfconverter.rb` 的 `version` 与 `sha256`
   —— cask 里的校验和必须与实际 DMG 一致，否则 `brew install --cask` 会失败
4. 把 cask 的改动提交并推送

## 用法

```bash
# 处理最新一个 Release
python3 Scripts/post_release.py

# 指定 tag
python3 Scripts/post_release.py --tag v0.6.1

# 只算校验和，不上传、不改 cask
python3 Scripts/post_release.py --tag v0.6.1 --dry-run

# 只更新 cask，不动 Release 资产
python3 Scripts/post_release.py --tag v0.6.1 --skip-upload
```

## 凭据

从 macOS 钥匙串读取 GitHub token（与 `Scripts/push_via_api.py` 一致）：

```bash
security find-internet-password -s github.com -w
```

也支持环境变量 `GITHUB_TOKEN` / `GH_TOKEN` 优先。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

REPO = os.environ.get("PDFCONV_REPO", "blackjaxx/PDFConverter")
REPO_ROOT = Path(__file__).resolve().parent.parent
CASK_PATH = REPO_ROOT / "Casks" / "pdfconverter.rb"
API = "https://api.github.com"


# ────────────────────────────── 凭据 ──────────────────────────────


def get_token() -> str:
    """取 GitHub token：环境变量优先，其次 macOS 钥匙串。"""
    for var in ("GITHUB_TOKEN", "GH_TOKEN", "PDFCONV_GH_TOKEN"):
        value = os.environ.get(var, "").strip()
        if value:
            return value

    if sys.platform == "darwin":
        result = subprocess.run(
            ["security", "find-internet-password", "-s", "github.com", "-w"],
            capture_output=True,
            text=True,
        )
        token = result.stdout.strip()
        if token:
            return token

    raise SystemExit(
        "找不到 GitHub 凭据。请设置 GITHUB_TOKEN 环境变量，"
        "或在 macOS 钥匙串中保存 github.com 的密码。"
    )


class GitHub:
    """极简 GitHub API 客户端（只用到本脚本需要的几个端点）。"""

    def __init__(self, token: str) -> None:
        self.token = token

    def _request(
        self,
        method: str,
        url: str,
        payload: dict | None = None,
        raw: bool = False,
    ):
        data = json.dumps(payload).encode() if payload is not None else None
        request = urllib.request.Request(url, data=data, method=method)
        request.add_header("Authorization", f"Bearer {self.token}")
        request.add_header("Accept", "application/vnd.github+json")
        request.add_header("X-GitHub-Api-Version", "2022-11-28")
        if data is not None:
            request.add_header("Content-Type", "application/json")

        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                body = response.read()
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")
            raise SystemExit(f"GitHub API {method} {url} → {exc.code}\n{detail}") from exc

        if raw:
            return body
        return json.loads(body) if body else {}

    def get(self, path: str, raw: bool = False):
        return self._request("GET", API + path, raw=raw)

    def post(self, path: str, payload: dict, raw: bool = False):
        return self._request("POST", API + path, payload, raw=raw)

    def delete(self, path: str, payload: dict | None = None):
        return self._request("DELETE", API + path, payload)


# ────────────────────────────── 校验和 ──────────────────────────────


def download_asset(gh: GitHub, asset: dict, dest: Path) -> Path:
    """下载 Release 资产。

    走 API 的 `Accept: application/octet-stream` 端点而不是
    `browser_download_url`：后者对私有仓库会 302 到一个需要 cookie 的
    S3 地址，带 token 的请求反而会被拒。
    """
    url = asset["url"]
    print(f"  下载 {asset['name']}（{asset['size'] / 1048576:.1f} MB）…", end="", flush=True)

    request = urllib.request.Request(url)
    request.add_header("Authorization", f"Bearer {gh.token}")
    request.add_header("Accept", "application/octet-stream")

    digest = hashlib.sha256()
    written = 0
    last_report = 0
    with urllib.request.urlopen(request, timeout=600) as response:
        with dest.open("wb") as handle:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                handle.write(chunk)
                digest.update(chunk)
                written += len(chunk)
                percent = int(written * 100 / asset["size"]) if asset["size"] else 100
                if percent >= last_report + 20:
                    last_report = percent
                    print(f"\r  下载 {asset['name']}… {percent}%", end="", flush=True)

    print(f"\r  下载完成 {asset['name']}（{written / 1048576:.1f} MB）")
    return dest


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


# ────────────────────────────── cask ──────────────────────────────


def update_cask(version: str, sha256: str) -> bool:
    """更新 cask 的 version 与 sha256，返回是否发生改动。"""
    if not CASK_PATH.exists():
        print(f"⚠ 找不到 cask 文件：{CASK_PATH}")
        return False

    original = CASK_PATH.read_text(encoding="utf-8")
    updated = re.sub(r'^(\s*version\s+")[^"]*(")', rf'\g<1>{version}\g<2>',
                     original, count=1, flags=re.M)
    updated = re.sub(r'^(\s*sha256\s+")[^"]*(")', rf'\g<1>{sha256}\g<2>',
                     updated, count=1, flags=re.M)

    if updated == original:
        print("✓ cask 已是最新，无需改动")
        return False

    CASK_PATH.write_text(updated, encoding="utf-8")
    print(f"✓ cask 已更新：version={version} sha256={sha256[:16]}…")
    return True


def commit_and_push_cask(version: str) -> bool:
    """把 cask 改动提交并推送到 master。"""
    def git(*args: str) -> tuple[int, str]:
        result = subprocess.run(
            ["git", *args], cwd=REPO_ROOT, capture_output=True, text=True
        )
        return result.returncode, (result.stdout + result.stderr).strip()

    code, out = git("add", "Casks/pdfconverter.rb")
    if code != 0:
        print(f"⚠ git add 失败：{out}")
        return False

    code, out = git("diff", "--staged", "--quiet")
    if code == 0:
        print("✓ 没有需要提交的改动")
        return False

    code, out = git(
        "-c", "user.name=PDFConverter Bot",
        "-c", "user.email=bot@pdfconverter.local",
        "commit", "-q", "-m",
        f"chore(cask): 更新到 {version}",
    )
    if code != 0:
        print(f"⚠ git commit 失败：{out}")
        return False

    # 优先用 `git push`（带 token 的 URL，绕开凭据助手与代理改写规则）
    token = get_token()
    url = f"https://blackjaxx:{token}@github.com/{REPO}.git"
    code, out = git("push", url, "HEAD:master")
    if code == 0:
        print("✓ cask 已提交并推送")
        return True

    # `git push` 失败多半是本地与远端历史分叉（用 API 重建 commit 会造成 SHA 不同）
    # 或网络通道不稳。改走 Git Data API——它按 tree 比对，与历史结构无关。
    print(f"⚠ git push 失败，改走 Git Data API：{out.splitlines()[0] if out else ''}")
    helper = REPO_ROOT / "Scripts" / "push_via_api.py"
    if not helper.exists():
        print(f"  兜底脚本不存在：{helper}")
        return False

    result = subprocess.run(
        [sys.executable, str(helper), "master", "master"],
        cwd=REPO_ROOT,
    )
    if result.returncode == 0:
        print("✓ cask 已通过 Git Data API 推送")
        return True
    if result.returncode == 2:
        print("⚠ 主体已推送，但有 workflow 文件未推送（详见上方提示）")
        return True
    print(f"⚠ Git Data API 推送失败（退出码 {result.returncode}）")
    return False


# ────────────────────────────── 主流程 ──────────────────────────────


def main() -> int:
    parser = argparse.ArgumentParser(description="发版后处理：补 SHA256SUMS、更新 Homebrew cask")
    parser.add_argument("--tag", help="Release 的 tag（默认取最新一个）")
    parser.add_argument("--dry-run", action="store_true",
                        help="只计算与展示，不上传资产、不改 cask")
    parser.add_argument("--skip-upload", action="store_true", help="不上传 SHA256SUMS")
    parser.add_argument("--skip-cask", action="store_true", help="不更新 cask")
    parser.add_argument("--dmg-path", type=Path,
                        help="复用本地已下载的 DMG（跳过下载，网络慢时省时间）")
    parser.add_argument("--repo", default=REPO, help="仓库（owner/name）")
    args = parser.parse_args()

    gh = GitHub(get_token())

    # 1) 定位 Release
    if args.tag:
        release = gh.get(f"/repos/{args.repo}/releases/tags/{args.tag}")
    else:
        releases = gh.get(f"/repos/{args.repo}/releases?per_page=10")
        published = [r for r in releases if not r.get("draft")]
        if not published:
            print("❌ 仓库里没有已发布的 Release")
            return 1
        release = published[0]

    tag = release["tag_name"]
    print(f"Release：{tag}（{release.get('name') or ''}）")

    assets = release.get("assets", [])
    dmgs = [a for a in assets if a["name"].endswith(".dmg")]
    if not dmgs:
        print("❌ 该 Release 里没有 DMG 资产")
        return 1

    asset = dmgs[0]
    print(f"DMG：{asset['name']}")

    # 2) 下载并计算校验和
    workdir = Path(tempfile.mkdtemp(prefix="pdfconv-postrelease-"))
    try:
        if args.dmg_path:
            # 复用本地已下载的 DMG——网络慢时不必再下一遍
            dmg_path = args.dmg_path.expanduser().resolve()
            if not dmg_path.exists():
                print(f"❌ 找不到指定的 DMG：{dmg_path}")
                return 1
            print(f"复用本地 DMG：{dmg_path}（{dmg_path.stat().st_size / 1048576:.1f} MB）")
        else:
            dmg_path = download_asset(gh, asset, workdir / asset["name"])
        sha256 = sha256_of(dmg_path)
        print(f"SHA-256：{sha256}")

        sums_content = f"{sha256}  {asset['name']}\n"
        print(f"SHA256SUMS 内容：{sums_content.strip()}")

        if args.dry_run:
            print("\n--dry-run：不做任何改动")
            return 0

        # 3) 上传 SHA256SUMS
        if not args.skip_upload:
            existing = [a for a in assets if a["name"] == "SHA256SUMS"]
            if existing:
                old = existing[0]
                # 已存在则替换
                gh.delete(
                    f"/repos/{args.repo}/releases/assets/{old['id']}",
                    {"name": "SHA256SUMS"},
                )
                print("  已删除旧的 SHA256SUMS，准备重新上传")

            # upload_url 形如 https://uploads.github.com/.../assets{?name,label}
            # ——那个 {…} 是 URI 模板标记，必须替换成真实的查询参数。
            #
            # **资产名放查询串**（?name=…），请求体直接是文件原始字节。
            #
            # 两个坑都踩过：
            #   · 把 name 放进 multipart → 400 "Invalid name for request"
            #     （报错完全指不到真正的原因上）
            #   · 用 multipart 包一层再 POST → GitHub **把整个 multipart body
            #     当成文件内容存下来**，文件里会多出 boundary 与头部行，
            #     `shasum -c` 会报「improperly formatted」
            upload_url = gh.get(f"/repos/{args.repo}/releases/{release['id']}")["upload_url"]
            upload_url = upload_url.split("{", 1)[0]
            upload_url = f"{upload_url}?name=SHA256SUMS"

            body = sums_content.encode("utf-8")

            request = urllib.request.Request(upload_url, data=body, method="POST")
            request.add_header("Authorization", f"Bearer {gh.token}")
            request.add_header("Content-Type", "text/plain")
            try:
                with urllib.request.urlopen(request, timeout=120) as response:
                    response.read()
                print("✓ SHA256SUMS 已上传为 Release 资产")
            except urllib.error.HTTPError as exc:
                detail = exc.read().decode("utf-8", "replace")
                print(f"⚠ 上传 SHA256SUMS 失败：{exc.code}\n{detail}")
                return 1

        # 4) 更新 cask
        if args.skip_cask:
            print("--skip-cask：跳过 cask 更新")
            return 0

        version = tag.lstrip("v")
        if update_cask(version, sha256):
            commit_and_push_cask(version)
        else:
            print("✓ cask 无需改动")

        print("\n完成。现在可以验证：")
        print("  shasum -a 256 -c SHA256SUMS")
        print("  brew install --cask blackjaxx/pdfconverter/pdfconverter")
        return 0
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
