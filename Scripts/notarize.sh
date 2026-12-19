#!/usr/bin/env bash
#
# 对构建好的 .app 做 Apple 公证（notarization）并装订（staple）。
#
# ## 为什么需要它
#
# 当前 Release 的 DMG **没有**做 Apple 代码签名与公证，用户首次打开会被
# Gatekeeper 拦住，必须手动执行 `xattr -cr` 才能运行——这在企业环境
# （MDM / EDR 策略）可能直接被拦死，也让「下载即用」的承诺打了折扣。
#
# 同赛道项目（LocalPDF / Folio PDF / Paperwing / DipperPDF）同样未公证，
# 因此**做公证是可以反超的点**——它把体验门槛从「敲一条命令」降到「双击即可」。
#
# ## 前置条件
#
# 1. Apple Developer Program 账号（个人账号即可，$99/年）
# 2. 该账号下有一个 **Developer ID Application** 证书
# 3. 三个环境变量：
#    - `APPLE_ID`      —— Apple ID 邮箱
#    - `APPLE_PASSWORD` —— app 专用密码（不是登录密码，
#      在 appleid.apple.com 的「安全」页生成）
#    - `TEAM_ID`       —— 开发者团队 ID（10 位字母数字）
#
## 4. 证书需已导入钥匙串（钥匙串访问 → 我的证书 → 至少有一个
#    「Developer ID Application」证书，且处于「始终信任」状态）
#
# ## 用法
#
# ```bash
# APPLE_ID=me@example.com \
# APPLE_PASSWORD=abcd-efgh-ijkl-mnop \
# TEAM_ID=ABCDE12345 \
#   Scripts/notarize.sh export/PDFConverter.app
# ```
#
# ## 注意
#
# 公证**不会**顺带完成签名——签名与公证是两步：
# 先用 Developer ID 证书签名（`codesign`），再把签名后的包送去公证。
# 本脚本假定传入的 .app **已经签名完毕**，只做公证与装订这两步。
set -euo pipefail

APP_PATH="${1:-}"
BUNDLE_ID="com.local.pdfconverter"
ZIP_NAME="$(basename "${APP_PATH%.app}")-notarize.zip"

if [[ -z "$APP_PATH" ]]; then
  echo "用法： Scripts/notarize.sh <.app 路径>" >&2
  exit 1
fi
if [[ ! -d "$APP_PATH" ]]; then
  echo "找不到 App：$APP_PATH" >&2
  exit 1
fi
for var in APPLE_ID APPLE_PASSWORD TEAM_ID; do
  if [[ -z "${!var:-}" ]]; then
    echo "缺少环境变量 $var" >&2
    exit 1
  fi
done

# 1) 签名（如果还没签）
if ! codesign -dv "$APP_PATH" 2>&1 | grep -q "Authority=Developer ID Application"; then
  echo "→ 正在用 Developer ID Application 证书签名…"
  # 不指定 identity 时，codesign 会自动挑选钥匙串里唯一的 Developer ID 证书
  codesign --force --deep --options runtime --timestamp \
    --sign "Developer ID Application" "$APP_PATH"
else
  echo "→ 已存在 Developer ID 签名，跳过签名步骤"
fi

# 2) 打包成 zip（公证只接受 zip / dmg / pkg）
echo "→ 打包待公证的 zip…"
rm -f "$ZIP_NAME"
ditto -c -k --keepParent "$APP_PATH" "$ZIP_NAME"

# 3) 提交公证并等待结果
echo "→ 提交 Apple 公证（可能需要几分钟）…"
xcrun notarytool submit "$ZIP_NAME" \
  --apple-id "$APPLE_ID" \
  --password "$APPLE_PASSWORD" \
  --team-id "$TEAM_ID" \
  --wait

# 4) 装订公证凭据（staple）——用户随后离线也不会再被 Gatekeeper 拦
echo "→ 装订公证凭据…"
xcrun stapler staple "$APP_PATH"

# 5) 校验
xcrun stapler validate "$APP_PATH"
codesign --verify --deep --strict --verbose=2 "$APP_PATH"

echo "✅ 公证完成：$APP_PATH"
echo "   现在可以把它打成 DMG 发布了。"
