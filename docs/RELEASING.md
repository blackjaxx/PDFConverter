# 发版流程

本项目采用**「CI 构建 + 发版后处理」**两段式流程。理解这一点很重要——
它不是设计上的随意选择，而是被一条平台硬限制逼出来的。

## 两段式流程

```bash
# ① 打 tag，CI 自动构建 DMG 并创建 Release
git tag v0.7.0 && git push origin v0.7.0

# ② 等 CI 跑完（构建 + 打包 + 上传），然后一条命令补齐校验和与 cask
python3 Scripts/post_release.py --tag v0.7.0
```

第 ② 步做三件事：

1. 下载 Release 里的 DMG，算出 SHA-256
2. 生成 `SHA256SUMS` 并上传为 Release 资产——用户可以校验下载完整性
3. 把真实校验和写进 `Casks/pdfconverter.rb` 并推送——`brew install --cask` 才能工作

## 为什么发版后处理不放在 CI 里

**GitHub 禁止没有 `workflow` scope 的凭据修改 `.github/workflows/` 下的文件。**
三条路都被堵死，报错方式还各不相同：

| 通道 | 表现 |
|---|---|
| Git Data API（`POST /git/trees`） | 返回 **404**（而不是说明原因的 422） |
| Contents API（`PUT /contents/…`） | 返回 **404**（同样是隐藏式报错） |
| `git push` | 明确拒绝：`refusing to allow an OAuth App to create or update workflow … without workflow scope` |

还有一个更坑的：`git push` 时如果分支里**只有** workflow 文件，GitHub 会
**静默丢弃**该文件——分支建成了，文件却不见了，看起来像推送成功了。

所以「在 CI 里自动做」这件事本身需要 workflow scope；而
**Release 资产和 `Casks/` 目录不受该限制**。把不受限制的部分拆出来用本地脚本做，
整条链就不会被一条凭据策略卡死。

### 等 scope 到位后

CI 版本（`release.yml` 里的 SHA256SUMS 生成、cask 自动更新、公证步骤）
已经写好，放在仓库里。拿到 `workflow` scope 后：

```bash
gh auth refresh -h github.com -s workflow
# 打开 https://github.com/login/device 输入设备码
```

之后 `Scripts/post_release.py` 退化为「CI 失败时的兜底」，两条路并存。

> **公证还需要付费的 Apple 开发者账号**：配置 `APPLE_ID` / `APPLE_PASSWORD` /
> `TEAM_ID` 三个 secret 后，`release.yml` 里的公证步骤会自动启用。
> 没配置时整步跳过，不影响发版。

## cask 的校验和规则

`Casks/pdfconverter.rb` 里的 `sha256` **必须与实际 DMG 一致**，否则
`brew install --cask` 会在校验阶段直接失败。

DMG 每次构建内容都不同（工具版本、构建时间戳），所以这个值**不能手工维护**，
只能由 `Scripts/post_release.py` 或 CI 在发版时自动填入。

手工改 cask 之前请先跑：

```bash
python3 Scripts/post_release.py --tag <版本> --dry-run
```

它会打印出正确的 `version` 与 `sha256`。

## 校验下载完整性

每个 Release 都有 `SHA256SUMS`：

```bash
shasum -a 256 -c SHA256SUMS
```

输出 `OK` 即校验通过。

## 发布新版本的完整清单

1. 更新 `CHANGELOG.md`（只写重点）
2. 更新 `PDFConverter.xcodeproj/project.pbxproj` 里的 `MARKETING_VERSION`
   ——它是版本号的**唯一真相源**，`Info.plist` 用 `$(MARKETING_VERSION)` 引用
3. `python3 Scripts/verify_all.sh` —— 11 项资产校验必须全过
4. `git tag v<版本> && git push origin v<版本>`
5. 等 CI 跑完，确认 Release 里出现了 DMG 资产
6. `python3 Scripts/post_release.py --tag v<版本>`
7. 验证：
   ```bash
   shasum -a 256 -c SHA256SUMS
   brew install --cask blackjaxx/pdfconverter/pdfconverter
   ```

## 推送通道说明

部分网络环境下 `git push` 到 `github.com` 会被代理拦截。此时可以用
`Scripts/push_via_api.py` 走 GitHub Git Data API 推送：

```bash
python3 Scripts/push_via_api.py master master
```

它会保留原始文件权限（`+x` 位），并在 workflow 文件推不上去时
明确告知原因（退出码 2 = 主体已推送、workflow 未推送）。
