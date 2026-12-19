#!/usr/bin/env bash
#
# 用刚构建好的 DMG 更新 Homebrew cask 的版本号与校验和。
#
# 为什么需要它：
# cask 里的 `sha256` 必须与 Release 上的 DMG 一致，否则 `brew install --cask`
# 会在校验阶段失败。而 DMG 每次发版内容都不同（工具版本、构建时间戳），
# 手工算 sha256 再手工改 cask 极易出错——**必须由 CI 在发版时自动更新**。
#
# 用法： Scripts/update_cask.sh <dmg 路径> <版本号，例如 v0.6.1>
# 退出码 0 = 已更新；2 = cask 无变化（不需要提交）。
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CASK="${REPO_ROOT}/Casks/pdfconverter.rb"

DMG="${1:-}"
VERSION="${2:-}"

if [[ -z "$DMG" || -z "$VERSION" ]]; then
  echo "用法： Scripts/update_cask.sh <dmg 路径> <版本号，例如 v0.6.1>" >&2
  exit 1
fi
if [[ ! -f "$DMG" ]]; then
  echo "找不到 DMG：$DMG" >&2
  exit 1
fi
if [[ ! -f "$CASK" ]]; then
  echo "找不到 cask 文件：$CASK" >&2
  exit 1
fi

# 版本号去掉前缀 v
VERSION="${VERSION#v}"

SHA="$(shasum -a 256 "$DMG" | awk '{print $1}')"

OLD_VERSION="$(sed -nE 's/^  version "([^"]+)".*/\1/p' "$CASK")"
OLD_SHA="$(sed -nE 's/^  sha256 "([^"]+)".*/\1/p' "$CASK")"

if [[ "$OLD_VERSION" == "$VERSION" && "$OLD_SHA" == "$SHA" ]]; then
  echo "cask 已是最新（version=${VERSION}），无需修改"
  exit 2
fi

# macOS 的 sed 需要 -i ''（BSD sed 与 GNU sed 语法不同）
sed -i '' -E "s|^(  version )\".*\"$|\1\"${VERSION}\"|" "$CASK"
sed -i '' -E "s|^(  sha256 )\".*\"$|\1\"${SHA}\"|" "$CASK"

echo "cask 已更新：version ${OLD_VERSION} → ${VERSION}"
echo "  sha256 ${OLD_SHA}"
echo "       → ${SHA}"
