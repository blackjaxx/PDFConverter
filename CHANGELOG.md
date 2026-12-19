# 更新日志

所有对本项目有重大变更的版本都记录于此。格式基于 [Keep a Changelog](https://keepachangelog.com/)。

## [未发布]

本轮集中补齐了**竞品地板线**上的四块缺口：页面组织、预览、脱敏、签名，
并把 Web 版从「一个共享密钥」升级为真正的多用户体系。

### 新增

#### 页面管理（删除页 / 提取页 / 重排页）
- 新增 `deletePages` / `extractPages` / `reorderPages` 三种类型，两端都支持
- 页码语法统一为 `1-3,5,8-10`（逗号分隔的页码或区间），**保持书写顺序**
  ——「重排」依赖这一点，用户写 `5,1,3` 就得到第 5 页 → 第 1 页 → 第 3 页
- 桌面版新增 `PageToolsEngine`（PDFKit），Web 版用 PyMuPDF 实现同一套语义
- 未在重排表达式中出现的页面按原顺序追加到末尾，不必把整份文档的页码都写出来

#### PDF / 图片预览
- 桌面版新增预览面板：点文件名即可预览（`PDFView` 渲染），转换前就能确认要转的页
- Web 版产物行显示缩略图，不必下载就能确认产物长什么样
- 可预览判定与页数读取放在核心包 `PreviewSupport`，有单元测试覆盖

#### 涂黑脱敏（仅 Web 版）
- 新增 `redactPDF`：按关键词或按坐标涂黑，**真删除**（重写页面内容流），
  不是画黑框——画黑框底层文字仍在，复制即可还原，拿它做脱敏是危险的
- 一个都没涂到时**报错而非静默通过**，避免用户以为脱敏成功了
- **只在 Web 版提供**：PDFKit 公开 API 没有 redaction 支持
  （已实测 `PDFPage` / `PDFDocument` 均无相关方法），
  桌面端用「画黑框」冒充涂黑会给出错误的安全承诺

#### 可见签名
- 新增 `signPDF`：签名图片或签名文字写入指定页的指定位置（四角可选），
  签名人 / 日期写进 PDF 元数据
- **可见签名，不是 PKCS#7 数字证书签名**——证书签名需要证书导入、密钥管理与
  合规验证，是另一个量级的工程，文档中已明确区分
- 桌面版文字签名走 `PDFAnnotation`（文档结构完整保留）；
  图片签名因 `PDFAnnotation` 没有图片属性，改用「只重绘目标页再替换回原文档」，
  其余页面的书签 / 表单域 / 交互元素原封不动

#### 链式处理
- 产物可直接作为下一步的输入：桌面版产物旁加按钮；Web 端产物行给出可选目标类型
- Web 端新增 `POST /api/jobs/{id}/chain`，产物被复制进新任务的输入目录
- 「这个产物还能拿去做什么」由服务端按扩展名算出（`next_actions_for`）

#### Web 多用户账号体系
- 管理员可签发子账号令牌，**任务按人隔离**；越权访问返回 404
  （不用 403，避免泄露「这个任务确实存在」）
- 令牌**只存 SHA-256 哈希**，明文仅在签发时返回一次
- 新增 `/api/me`、`/api/users`（列出 / 创建 / 撤销）
- 未设置主令牌时行为与从前完全一致（匿名访问、不隔离），个人自建不必多一步配置

### 修复

- **`verify_web_lang.py` 的注释剥离器不区分字符串字面量**：
  `input.accept = 'image/*'` 里的 `/*` 被当成块注释起点，
  从此往后整段代码被吞掉——表现为「一批 key 突然变成死 key」，且是**静默**的：
  校验不报错，只是引用统计悄悄失真，既会误报死 key，也会掩盖真正漏接线的 key。
  改为「先摘出引号内容 → 剥注释 → 放回去」的三步法。
- **跨端坐标系**：PyMuPDF 的 y 轴向下（原点左上角）、PDFKit 向上（原点左下角），
  同一位置名在两端会上下颠倒。两端各自按**视觉位置**换算，
  并补了四角位置的对照测试。
- **`PDFDocumentAttribute` 是 CFString**，作为 `AnyHashable` 键与 PDFKit 实际存储的
  `AnyHashable("Author")` 不相等——写进去读不出来。改用 PDF 标准的字符串键。

### 变更

#### AI 不再绑定 DeepSeek —— 任意 OpenAI 兼容端点（含本地模型）

协议层**早就是 OpenAI 兼容的**（`POST {baseURL}/v1/chat/completions`），
真正绑死 DeepSeek 的只有配置层与界面。现在：

- 服务商可选 **DeepSeek / OpenAI / Ollama / 自定义兼容端点**
- **API Key 按服务商分槽存进 Keychain**——切换服务商不会丢掉上一个的 Key，切回来还能直接用
- **本地模型支持**：选 Ollama 即可完全离线跑摘要 / 翻译 / PDF→Markdown，
  PDF 不出本机，连请求都不发到外网。在法务、医疗、内网等合规敏感场景这是刚需
- **模型探测**：一键调用 OpenAI 兼容的 `GET {baseURL}/v1/models` 列出可用模型，
  本地用户不用再去终端抄模型名
- 本地服务商**不需要 API Key**，界面不再显示 Key 输入框
- 类型显示名去掉 `(DeepSeek)` 后缀（`AI 摘要` / `AI 翻译` / `AI → Markdown`），
  分类名由 `AI (DeepSeek)` 收敛为 `AI`；引擎标识 `deepSeek` → `llm`

Web 端新增 `LLM_BASE_URL` / `LLM_MODEL` / `LLM_API_KEY` 环境变量，
**`DEEPSEEK_*` 作为兼容别名保留**——老的部署脚本不需要改。
桌面端旧版本存在 `apiKey` 槽位的 DeepSeek Key 也能自动读到，升级后不必重新填。

### 分发与社区

#### 分发与信任链
- 新增 **Homebrew cask**（`Casks/pdfconverter.rb`）：`brew install --cask blackjaxx/pdfconverter/pdfconverter`
  一键安装，postflight 自动清除隔离标记（不必手动 `xattr -cr`）
- 每次 Release 附 **SHA256SUMS**，可 `shasum -a 256 -c SHA256SUMS` 校验下载完整性
- cask 的 `version` / `sha256` 由 **CI 在发版时自动更新**（`Scripts/update_cask.sh`）——
  DMG 每次内容都不同，手工维护必然出错
- 新增 `Scripts/notarize.sh`：Apple 代码签名 + 公证 + staple 一步到位。
  配置 `APPLE_ID` / `APPLE_PASSWORD` / `TEAM_ID` 三个 secret 后，
  release.yml 里的公证步骤会自动启用（未配置则整步跳过）。
  同赛道的 LocalPDF / Folio PDF / Paperwing 同样未公证，**这是可以反超的点**

#### 差异化叙事与社区冷启动
- README 首屏新增「为什么选它 / Why this one」对比表：只列真正强的维度
  （自带工具链、AI 端点可换、两端引擎语义一致），并诚实写明
  Stirling-PDF 工具数量更多、本项目不拼数量
- 11 份语言 README 的功能类型数量同步（23 → 27，Web 版 28）
- 开启 GitHub **Discussions**，新增 `i18n` / `macOS` / `web` / `toolchain` 标签
- 发布 3 个 `good first issue`，并按标签写清「适合谁、从哪下手」
- `CONTRIBUTING.md` 新增「从哪里开始贡献」一节

### 修复

- **`needsDeepSeekConfiguration` 改名时漏改了 `ContentView.swift`** ——
  视图里的 `viewModel.xxx` 只在编译 App 层时才检查，而 App 层是 Xcode 工程，
  本地 SwiftPM 测试覆盖不到，只能等 CI 报错。
  → 新增 `Scripts/verify_viewmodel_refs.py` 做静态比对，纳入 `verify_all.sh`
- `LLMSettings.snapshot()` 返回 4 元组触发 SwiftLint `large_tuple` —— 改为 `Snapshot` struct

### macOS 原生集成（第一批）

- **URL Scheme** `pdfconverter://`
  - `open?path=…` —— 加入输入列表
  - `convert?path=…&type=…` —— 加入并切到指定转换类型
  - `path` 必须是绝对路径且文件真实存在，否则忽略：URL Scheme 可被任意程序调用，
    不校验等于开了个任意路径探针
- **Dock 拖放 / 「打开方式」/ 双击关联文件**：新增 `AppDelegate`
  （`NSApplicationDelegateAdaptor` 接入），通过 `NotificationCenter` 广播，
  ViewModel 订阅——不破坏 ViewModel 的可测试性
- `Info.plist` 声明 `CFBundleDocumentTypes`，让「打开方式」里出现 PDF Converter

> 另两项**有意没做**：Finder 快速操作需要新建 Service Extension target（pbxproj 改动量大，
> 而项目刚被 pbxproj 漏登记坑过两次）；自动更新需要引入 Sparkle 依赖，
> 且公证尚未配置时 Sparkle 无法工作——顺序上应当先公证再自动更新。

### 分发与信任链（补完）

#### 发版后处理脚本 —— 把平台限制从阻塞项降级为自动化增强
- 新增 `Scripts/post_release.py`：下载 Release 里的 DMG → 算 SHA-256 →
  上传 `SHA256SUMS` 资产 → 用真实校验和更新 `Casks/pdfconverter.rb` → 提交推送
- **为什么不做成 CI 步骤**：GitHub 禁止没有 `workflow` scope 的凭据修改
  `.github/workflows/` 下的文件。三条路全堵：Git Data API 与 Contents API
  都返回 404（隐藏式报错），`git push` 明确拒绝。更坑的是 `git push` 在
  「分支里只有 workflow 文件」时会**静默丢弃**该文件——分支建成了，
  文件却不见了。Release 资产与 `Casks/` 不受该限制，所以拆出来用脚本做，
  整条发版链就不会被一条凭据策略卡死
- CI 版本（`release.yml` 里的 SHA256SUMS / cask 自动更新 / 公证）仍保留在仓库里，
  拿到 scope 后自动接管，脚本退化为兜底
- 新增 `docs/RELEASING.md`：完整发版清单、cask 校验和规则、推送通道说明
- `Scripts/push_via_api.py` 改进：workflow 文件推不上去时给出**可直接照做的提示**
  （差什么、怎么补），并以退出码 2 表示「主体已推送、workflow 未推送」，
  而不是抛一个看不懂的栈

### 工程化

- 新增 `Scripts/verify_type_accept.py`：校验两端「类型接受的输入扩展名」一致
  （桌面端 `acceptedExtensions` ↔ Web 端 `accept`），并纳入 `Scripts/verify_all.sh`
- 桌面端参数面板的标签此前是**硬编码中文**（11 语种用户看到中文参数名），
  现已全部本地化；侧边栏的「转换类型 / 预览 / 需安装」徽章同理
- 桌面端 28 条、Web 版 37 条新文案补齐 11 语种
- Swift 单测 57 → 95，Web 测试 42 → 126

## [0.6.1] - 2026-12-18

本版本是项目的第一个「双形态」版本：除 macOS 桌面版外，新增了可直接在浏览器
里使用的 Web 版（B/S 架构，Docker 一键部署）。两端共用同一套转换引擎、同一份
产物命名规则与同一套自动化测试。

### 新增

#### Web 版 —— 全新的 B/S 形态
- **浏览器直接使用**，无需安装客户端；提供 Dockerfile 与 docker-compose 一键部署
- 界面重设计 + 工具安装指引（缺哪个 CLI 工具、需要怎么装，一目了然）
- **PWA**：可安装到手机与桌面主屏，作为独立应用体验
- 手机浏览器适配（≤720px 单列布局）
- Windows 兼容：工具别名、常见安装目录、LibreOffice profile URI
- 主流浏览器兼容加固（WebKit + Gecko 双内核实测）
- 11 语种界面语言切换
- 资源回收：任务 TTL（默认 24 小时）+ 磁盘配额（默认 5 GB，超限返回 507）
  + `GET /api/storage` 查询当前占用

#### 桌面版
- **完整国际化**：界面支持 11 种语言（简体中文、繁體中文、English、日本語、
  한국어、Русский,Français,Español,Deutsch,Português,Italiano）。
  在「设置 → 界面语言」中可运行时切换，切换后界面文案即时刷新，无需重启。
  语言偏好会持久化，并在下次启动时按系统语言自动匹配。
- 本地化基础设施：核心包通过 `L10n` 抽象查找文案，由 App 层注入 Bundle 实现，
  使 Swift Package 库目标也能正确读取宿主的 `.lproj` 资源
- 新增 11 个 `.lproj` 语言包，每份 125 条文案，覆盖界面标签、转换类型名、
  错误描述与设置项
- **Universal binary**：Release 同时构建 arm64 与 x86_64，
  Intel Mac 用户无需自行编译即可使用
- 任务队列新增取消按钮（等待中 / 执行中的任务可取消）
- 历史任务自动淘汰：任务数超过 200 时，最旧的已结束任务被自动清理，
  避免长时间运行时 UI 越来越卡
- 子进程超时保护（600 秒，与 Web 端 `PDFCONV_TOOL_TIMEOUT` 对齐）
- 系统日志隐私收紧：用户文件完整路径改为 `privacy: .private`，
  不再进入可能被 MDM / EDR 采集的公开日志

#### 工程化与文档
- **Web 版 42 项 pytest** + Swift 单元测试，覆盖上传限额、同名去重、
  产物命名、合并顺序、资源回收、鉴权与安全响应头
- **CI 真实退出码**：此前 `swift test | tail` 会吞掉退出码，
  单元测试失败也照样发版；现已修正，并新增 PR 触发的 CI 工作流
- `.editorconfig`、`.swiftlint.yml`、`ruff.toml`、`CONTRIBUTING.md`
- **版本号单一真相源**：此前 Info.plist 手写导致 `MARKETING_VERSION` 失效，
  用户装 v0.5.2 却看到版本 0.1.0；现已统一，并加校验脚本防止再次漂移
- 11 份多语言 README + 跨版本术语基线（桌面版与 Web 版共用对照表）

### 安全
- **Web 版安全加固**：CSP（`default-src 'self'`、禁外部脚本与 eval、
  `frame-ancestors 'none'`）、`X-Content-Type-Options` / `X-Frame-Options` /
  `Referrer-Policy` 响应头、一次性下载票据、未设置访问令牌时的启动告警

### 修复
- **⚠️ v0.6.0 的 CLI 工具在真实机器上仍无法启动**：v0.6.0 修好了 dylib 的
  重定位方式，但 `copy_dylib` 会为同一个 dylib 创建「全名 / 短名 / SONAME 名」
  多个副本，而 `install_name_tool -change` 只改写了其中一个副本的依赖条目，
  其余副本仍保留着 `/opt/homebrew/...` 的绝对路径引用。
  **CI 恰好掩盖了这个问题**——CI 上刚 `brew install` 过，那些路径真实存在，
  所以 dry-run 全绿；真实用户机器上没有 Homebrew，一启动就
  `Library not loaded: /opt/homebrew/opt/freetype/lib/libfreetype.6.dylib`。
  现改为对同族的所有副本一起改写，并扩大收口范围（任何形式的目标，
  只要同目录存在对应文件就改写）。
- **OCR 完全无法使用**：`TESSDATA_PREFIX` 此前指向 tessdata 目录的**父目录**，
  于是 `--list-langs` 列出 `tessdata/eng` 看着正常，真正加载时却去找
  `<prefix>/eng.traineddata`（少了一层），报
  `Error opening data file`。该前缀必须指向 tessdata 目录本身。
  已修正并新增单元测试锁定这一语义。
- **⚠️ 已发布版本的核心功能全部失效**：打包脚本把 CLI 工具的 dylib 依赖重定位到
  `@executable_path/`——它指向主可执行文件目录（App Bundle 的 `Contents/MacOS/`），
  而 dylib 实际在 `Contents/Resources/tools/<工具>/`。dyld 因此找不到库，
  工具一启动就 `Abort trap: 6`。
  **v0.5.2 的 DMG 里，PDF→图片、PDF→文本、OCR、压缩等功能全部无法使用**
  （5 个打包工具中 4 个崩溃，只有依赖较少的 qpdf 侥幸可用）。
  这被发布流程掩盖了：打包脚本与 release.yml 此前遇到工具验证失败时
  只打印警告就继续，最后还无条件输出「All tools verified OK.」——
  工具坏了也照样发版。
  现改用 `@loader_path/`（指向加载者所在目录），并让两处验证在失败时真正中断。
  **如果你用的是 v0.5.2 或更早版本，请升级到本版本。**
- **Web 版开启访问令牌后前端完全不可用**：前端此前**从不发送令牌**
  （`EventSource` 无法设置自定义请求头，下载链接也无法带 header），
  设置 `PDFCONV_ACCESS_TOKEN` 后所有 API 返回 401、页面直接失效。
  现在前端支持令牌（存 sessionStorage）、SSE 改用 `fetch` + ReadableStream
  手动解析 SSE 帧、下载改用 5 分钟有效的一次性票据
- **访问令牌的时序侧信道**：此前用 `!=` 比较令牌，会在首个不匹配字符处提前返回，
  攻击者可逐字节试探。现改用 `hmac.compare_digest`
- **`?token=` 查询参数被接受**：URL 会写进 access log、反向代理日志与浏览器历史，
  令牌不该出现在 URL 里。现已移除该传参方式
- **桌面版子进程无超时保护**：遇到卡死的工具（损坏的 PDF 让 Ghostscript 陷入死循环、
  网络挂载目录让 pdftoppm 阻塞）任务会永远挂起，用户只能强杀 App。
  现加入 600 秒超时（与 Web 端 `PDFCONV_TOOL_TIMEOUT` 一致），
  且超时与「用户取消」区分开——超时给出明确的错误提示，取消不报错
- **系统日志泄漏用户文件路径**：日志元数据（含 `/Users/xxx/机密文件.pdf` 这类完整路径）
  此前以 `privacy: .public` 写入统一日志——统一日志在本机全局可读、还会被 MDM / EDR 采集。
  现消息本体保持公开（便于诊断），元数据整体标记为 `.private`；
  内存缓冲区仍是完整内容，用户在「查看日志」里看到并主动导出的不受影响
- **FastAPI `on_event` 已废弃**：改用 `lifespan` 上下文管理器
- **Core 与 App 各有一个 `AppLogger`**：两套同名实现导致日志分流，
  `ProcessRunner` 的失败详情落进 Core 缓冲，用户在「查看日志」里看不到。
  现合并为单一实现（App 层用 typealias 重导出）
- **`PDFConverterCore` 模块名与同名枚举冲突**：`PDFConverterCore.AppLogger`
  会被解析成「枚举的成员类型」而编译失败。枚举已改名为 `CoreInfo`
- **桌面端「取消」功能此前完全无效**：任务队列里没有取消按钮，且
  `JobOrchestrator.cancel(id:)` 对运行中任务只改状态标记、把 Task 句柄
  取出来就丢弃——`pdftoppm` / `gs` / `tesseract` 等子进程会一直占用 CPU
  直到自然结束。现在补上取消按钮（`JobQueueView`），`ProcessRunner` 通过
  `withTaskCancellationHandler` + `ProcessHolder` 在取消时终止子进程
  （SIGTERM → 1 秒后 SIGKILL）。取消的任务状态为「已取消」而非「失败」
- **`clearAllJobs` / `removeJob` 未真正取消运行中的任务**：此前只清空任务
  字典，导致 `running` 计数变成负数、并发上限判断失效
- **桌面端无法从源码编译**：`project.pbxproj` 的 `PBXResourcesBuildPhase`
  直接引用了 `PBXVariantGroup` 元素（应为 `PBXBuildFile`），Xcode 报
  “Could not read project”。现已修正引用关系并把 `PBXVariantGroup` 移入
  独立 section
- **Web 版上传限额统计错误**：累加的是「文件累计字节数」而非「本次块大小」，
  总量呈三角数增长——设置 100MB 上限时实际写入 14MB 就被拒绝（单文件小于
  1MB 时不触发，故小文件测试无法暴露）。同时补上超限时半截文件与孤儿目录的清理
- **Web 版 Docker 镜像缺 Playwright**：容器内「网页 → PDF」必然失败
- **桌面版与 Web 版产物名不一致**：桌面版用类型名（`报告_rotatePDF.pdf`），
  Web 版用语义名（`报告_rotated.pdf`）。现在两端共用 `ConversionType.outputSuffix`
  这一唯一来源，并由 `Scripts/verify_output_suffix.py` 校验一致性
- **Web 版同名上传文件互相覆盖**：合并 PDF 时会静默丢文件。现在重名自动加
  `(2)` `(3)` 序号
- **Web 版合并 PDF 的页序不确定**：此前用 `iterdir()` 取输入文件，顺序由文件系统
  目录项决定。现在按上传顺序取文件
- **桌面端工具探测无超时**：`ToolLocator.canExecute` 的注释写着「等待最多 3 秒」，
  但代码是无超时的 `waitUntilExit()`，且在 `OSAllocatedUnfairLock` 内执行——
  捆绑工具损坏时会永久锁死整个工具定位器。现已加入 3 秒超时并把探测移出锁
- **转换失败会吃掉用户原有产物**：`makeOutputURL` 在转换开始前就删除目标文件，
  转换中途失败时旧产物已丢失。现在所有引擎改为「先写临时文件、成功后原子替换」
- **CI 的单元测试失败也照样发版**：`swift test 2>&1 | tail -50` 在 pipefail 未开启时
  管道退出码取自 `tail`。现已改用 `${PIPESTATUS[0]}`，并把测试移到编译之前
- **CI 从不校验本地化资产**：写了 4 个校验脚本却从未在流水线中调用。
  现已接入 release 流程，并新增 PR 触发的 CI workflow

## [0.5.2] - 2026-11-07

### 修复
- **侧边栏列表与窗口红绿灯按钮重叠**（macOS 26+ 用户实测）：macOS 26（Liquid Glass）
  下，详情列的「固定高度横幅 + 无限扩展 HSplitView」VStack 组合会使窗口标题栏条带
  在侧边栏列表滚动时塌陷，滚动渐隐效果失效，列表全出血绘制到红绿灯区域。
  修复：HSplitView 直接作为 detail 根，错误横幅改为窗口顶部 overlay 悬浮层。
  通过最小复现实验逐项定位（横幅/HSplitView/sheet 单独使用均正常，仅该组合触发）
- App 版本号同步 0.5.2

## [0.5.1] - 2026-11-07

### 修复
- **HTML → PDF 永久挂起**：`WKWebView.navigationDelegate` 为 weak 引用，临时创建的
  delegate 立即释放导致 `didFinish` 永不回调、continuation 永不 resume。现在渲染期间
  强持有 webView 与 delegate，并新增 30 秒超时保护与双重 resume 防护
- **旋转页面丢内容**：PDFKitEngine 之前在设置 `/Rotate` 的同时又交换 `mediaBox` 尺寸，
  相当于双重旋转，实测页面顶部内容（页眉等）被直接裁掉。现在只设置 `/Rotate`（无损）
- **Office 原生导出永远失败**：AppleScript 中 `quoted form of POSIX file` 为无效强制转换、
  Word 参数标签 `filename` 应为 `file name`、iWork 的 `export to PDF:` 语法不合法，
  导致 MS Office / iWork 路径全部静默失败、一律回退 LibreOffice。已改为各应用标准语法
- **单元测试互相矛盾**（3 个失败）：`htmlToPDF` 被测试同时要求「requiresNetwork == true」
  和「核心包必须有引擎」，与实现（本地 WebKit 渲染、引擎在 App 层注册）冲突。
  新增 `ConversionType.engineProvidedByAppLayer` 明确 App 层托管类型的语义
- **JPEG 质量参数未生效**：`parameters.jpegQuality` 此前从未传给 pdftoppm，
  现通过 `-jpegopt quality=<0-100>` 生效
- **PDF → 文本页码范围**：只填起始页（处理到最后一页）时整个范围被静默忽略
- **qpdf 拆分结果混入输入文件**：默认输出目录为输入目录时，`hasPrefix` 过滤会把
  输入 PDF 本身列进输出结果
- **OCR 语言为空时任务失败**：语言列表被清空后 `-l ""` 会导致 tesseract 报错，
  现在为空时省略 `-l` 使用默认语言
- **ToolLocator 黑名单只写不读**：捆绑工具损坏时每次查找都重复执行子进程探测，
  现在黑名单生效并在 `configure` 时重置
- **功能可用却显示「预览」徽章**：`pdfToTIFF`、`htmlToPDF` 补入 `isAvailableInMVP`

### 文档
- README 本地构建章节明确：源码运行时 `Resources/tools/` 为空，必须先
  `brew install poppler qpdf ghostscript tesseract`，否则大部分功能启动即报工具缺失
- App 版本号 MARKETING_VERSION 0.1.0 → 0.5.1（此前历次 Release 均未同步）

## [0.5.0] - 2026-08-24

### 修复
- **侧边栏与窗口红绿灯按钮重叠**：Sidebar List 缺少 `navigationTitle`，内容顶进标题栏区域

### 新增
- **设置页「存储与卸载」区域**：内置工具位置、卸载方式（拖废纸篓零残留）、钥匙串说明
- **临时文件管理**：显示 `$TMPDIR/PDFConverter/` 残留数量 + 一键清理按钮（`TempCleaner`）
- **Office 第三方依赖说明**：明确 App 不会代为下载 Office/iWork/LibreOffice

## [0.4.9] - 2026-07-22

### UI 重构
- HSplitView 可拖拽布局替代硬编码 HStack
- 「开始转换」移到顶部工具栏（Cmd+Return）
- JobQueue/Sidebar/DropZone/Options 全面视觉优化
- StatusBadge 独立组件 + JobStatus 扩展
- 修复 macOS 14+ API 在 macOS 13 target 下编译失败

### 性能
- **OfficeAvailability 10 秒缓存**：避免 SwiftUI body 重渲染时重复查 NSWorkspace
- **LogStore 智能订阅**：从 1 秒轮询改为 AsyncStream 订阅，零延迟 + 无新日志零开销
- **AppLogger version 机制**：每次 log() 递增版本号，订阅者可实时感知

### 健壮性
- **TesseractEngine 原子操作**：`replaceItemAt` 替代「先 remove 再 move」，防止中间失败丢文件
- **dependabot.yml**：自动检测 GitHub Actions 和 SwiftPM 依赖更新

### 清理
- 删除 ErrorBanner 中未使用的 `@State showDetail`

## [0.4.6] - 2026-07-15

### 修复
- **AppError 按钮 callback 修复**："安装指引" 和 "前往设置" 按钮点击不再无反应
  - 引入 `AppErrorContext`，把 `callback` 改为 `(AppErrorContext) -> Void`
  - `AppViewModel` 注册三个 handler 真正打开对应 UI
- **删除空函数**：`AppViewModel.clearError()` 已被 ErrorCenter 取代，移除死代码
- **`removeJob` 内存泄漏修复**：从队列移除任务时同步清理 `notifiedJobFailures` 集合
- **`clearCompletedJobs` 同步清理**：清空已完成任务时同步清理通知集合
- **日志防爆**：失败任务的 stderr 截断到 2KB
- **错误 API 重命名**：`missingLibreOffice` → `missingOfficeBackend`（更准确）

### 工程
- **CI 添加单元测试**：`release.yml` 在打包前先跑 `swift test`
- **CHANGELOG.md 创建**：集中记录所有变更

## [0.4.5] - 2026-07-15

### 新增
- **应用日志系统**：os.Logger + 内存缓冲（最近 500 条）
- **应用内日志查看器**：设置页面 → 调试日志 → 查看日志
- **Console.app 集成**：一键打开 macOS 统一日志系统
- **迈阿密海滩风格应用图标**：粉色渐变 + 棕榈树 + 太阳 + PDF 文档
- **README 完善**：新增「系统要求与运行环境」章节

### 修复
- LogStore Swift 6 self capture 编译错误
- project.pbxproj 漏注册新文件到 PBXBuildFile

## [0.4.4] - 2026-07-15

### 新增
- **重置/删除功能补全**：
  - 文件列表：单文件删除按钮、顶部清空全部
  - 参数面板：每类型重置 + 全部重置按钮（含确认对话框）
  - 输出文件夹：清除按钮（恢复默认）
  - 任务队列：单条删除、清空已完成、清空全部
  - 侧边栏：重置为默认类型按钮

## [0.4.3] - 2026-07-15

### 新增
- **完整错误提示系统**：
  - `AppError` 模型：severity + title + message + details + actions
  - `ErrorCenter`：全局错误状态管理（自动去重、5 秒自动消失、保留 50 条历史）
  - `ErrorBannerList`：多层级错误横幅（info/warning/error）
  - 失败任务可点击查看完整 stderr
  - Pre-flight 检查：用户点击转换前先检测后端
  - Office 安装指引 Sheet

## [0.4.2] - 2026-07-15

### 修复
- **进度条不动（致命）**：`AppViewModel.bootstrap` 没有传 progressHandler
- **UI 不自动响应任务状态**：JobOrchestrator 新增 `observeJobs() -> AsyncStream<[ConversionJob]>`
- **ProgressView 完成时消失**：running + completed 都显示
- **Poppler 输出文件名前缀**：用 input stem 而非 `page-N`
- **Tesseract tessdata 路径**：以 `/` 结尾

## [0.4.1] - 2026-07-14

### 修复
- **Office 文档功能可见性**：
  - `ConversionType.isAvailableInMVP` 补全 `pdfToWord/pdfToExcel`
  - `groupedTypes` 始终显示 Office 分类
  - `SidebarView` 显示「需安装」徽章
  - `ConversionOptionsView` 显示安装指引
- **Swift 6 编译错误**：`JobOrchestrator` 之前的 commit 漏了 `var job` 捕获修复

## [0.4.0] - 2026-07-14

### 新增
- **OfficeAutomationEngine**：链式降级转换 Office 文档
  - Microsoft Office → Apple iWork → LibreOffice
  - 通过 AppleScript 调用 Office/iWork，零安装
- **应用图标（基础版）**：10 个 PNG 16-1024px

### 修复
- `LibreOfficeEngine.supportedTypes()` 缺失闭合大括号
- `OfficeAutomationEngine` 缺失 `import AppKit`

## [0.3.x] - 早期版本

参见 [Git history](https://github.com/blackjaxx/PDFConverter/commits/main) 了解 v0.3.x 系列。

---

[Unreleased]: https://github.com/blackjaxx/PDFConverter/compare/v0.4.6...HEAD
[0.4.6]: https://github.com/blackjaxx/PDFConverter/compare/v0.4.5...v0.4.6
[0.4.5]: https://github.com/blackjaxx/PDFConverter/compare/v0.4.4...v0.4.5
[0.4.4]: https://github.com/blackjaxx/PDFConverter/compare/v0.4.3...v0.4.4
[0.4.3]: https://github.com/blackjaxx/PDFConverter/compare/v0.4.2...v0.4.3
[0.4.2]: https://github.com/blackjaxx/PDFConverter/compare/v0.4.1...v0.4.2
[0.4.1]: https://github.com/blackjaxx/PDFConverter/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/blackjaxx/PDFConverter/compare/v0.3.22...v0.4.0
