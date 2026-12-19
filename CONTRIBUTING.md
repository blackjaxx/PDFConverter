# 贡献指南

感谢你愿意为 PDFConverter 出力！这个项目定位为**可学习、可二次开发**的开源作品，
所以我们格外在意代码是否清晰、注释是否解释了「为什么」。

---

## 目录

- [环境准备](#环境准备)
- [项目结构](#项目结构)
- [开发流程](#开发流程)
- [提交前自查清单](#提交前自查清单)
- [代码风格](#代码风格)
- [新增一种转换类型](#新增一种转换类型)
- [新增 / 修改翻译](#新增--修改翻译)
- [Issue 与 PR](#issue-与-pr)

---

## 环境准备

### 桌面版（macOS 13+）

```bash
# 1. 安装 CLI 工具依赖（PDF → 图片/文本、压缩、加密、OCR 都靠它们）
brew install poppler qpdf ghostscript tesseract

# 2. 可选：Office 文档转换需要（优先级 MS Office → Apple iWork → LibreOffice）
brew install --cask libreoffice

# 3. 打开项目
open PDFConverter.xcodeproj
# Xcode → Product → Run (Cmd+R)
```

> ⚠️ **从源码直接运行时，App 内没有捆绑工具。**
> `Resources/tools/` 在仓库里只有一个 README 占位文件——真正的二进制是 CI 发布 DMG 时
> 由 `Scripts/bundle-tools.sh` 打进 App 包的。如果本机也没有通过 Homebrew 安装，
> 启动就会提示「部分工具未安装」。**这是预期行为，不是 Bug。**

### Web 版

```bash
cd web
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium        # HTML → PDF 需要

# 本地开发（127.0.0.1:8765，额外支持 SIGUSR1 打印协程栈）
python run.py --port 8765
```

或用 Docker：

```bash
cd web && docker compose up -d --build   # http://localhost:8000
```

---

## 项目结构

```
PDFConverter/                      桌面版 App 层（SwiftUI）
├── App/                            应用入口
├── ViewModels/AppViewModel.swift   核心 ViewModel
├── Views/                          UI 视图
├── Services/                       App 层服务（WebKit 引擎、AI、日志、错误中心）
└── Resources/*.lproj/              11 个语言包

Packages/PDFConverterCore/          核心包（纯 Swift Package，可独立测试）
├── Protocols/ConversionEngine.swift  引擎协议 + 转换上下文
├── Models/                           转换类型 / 参数 / 任务
├── Services/                         引擎注册表、任务编排、工具定位、进程执行
└── Engines/                          各 CLI 引擎实现

web/                               Web 版（FastAPI + Docker）
├── app/                             路由 / 引擎 / 编排器
├── static/                          前端页面与语言包
└── tests/                           pytest 测试

Scripts/                           构建与校验脚本
lang/                              门面页语言包
docs/                              架构文档、术语表
```

**分层原则**：`PDFConverterCore` 不依赖 App 层；App 层通过 `import PDFConverterCore`
使用它。反向依赖（Core 引用 App）是不允许的。

---

## 从哪里开始贡献

第一次参与的话，建议从标了 `good first issue` 的任务入手——它们都被拆成了
**边界清晰、不会牵扯到别人的改动**的小块：

| 标签 | 适合谁 |
|---|---|
| `good first issue` | 第一次给本项目提 PR |
| `documentation` / `i18n` | 只想改文档或多语言文案 |
| `web` | 只改 Web 版（Python） |
| `macOS` | 只改桌面版（Swift） |
| `toolchain` | 捆绑 CLI 工具与 dylib 重定位相关 |
| `enhancement` / `help wanted` | 想要更多功能 |

不知道从哪下手就直接看 [Issues 列表](https://github.com/blackjaxx/PDFConverter/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)，
或者到 [Discussions](https://github.com/blackjaxx/PDFConverter/discussions) 问一句。

> **提 PR 前先看一眼 `Scripts/verify_all.sh`**：它会校验多语言文案一致性、
> 跨端产物命名、输入扩展名白名单、参数面板分类覆盖、Xcode 工程登记、视图引用有效性。
> 这些都是**曾经真的把 CI 弄挂过**的问题，现在由脚本挡住。

## 开发流程

### 1. 先跑通现有测试

```bash
# 核心包单元测试
cd Packages/PDFConverterCore && swift test

# 本地化资产一致性（桌面端 / 门面页 / Web 版 三套 + 产物后缀）
Scripts/verify_all.sh

# Web 版单元测试
cd web && pytest tests/
```

### 2. 改代码

### 3. 再跑一遍

```bash
cd Packages/PDFConverterCore && swift test
Scripts/verify_all.sh
cd web && pytest tests/
```

### 4. 提交

---

## 提交前自查清单

- [ ] `swift test` 通过（`Packages/PDFConverterCore`）
- [ ] `Scripts/verify_all.sh` 通过 —— **本地化改动的必查项**
- [ ] 涉及发版流程时，先读 [docs/RELEASING.md](docs/RELEASING.md)——
      cask 的 `sha256` **不能手工维护**，由 `Scripts/post_release.py` 自动填入
- [ ] 新增的 `.swift` 文件已登记进 `project.pbxproj`（`Scripts/verify_all.sh` 会检查）
- [ ] 改过 `AppViewModel` 的成员名时，同步检查了所有视图引用（同样由脚本检查）
- [ ] `cd web && pytest tests/` 通过
- [ ] 新增代码有**中文注释解释「为什么」**，而不只是「做了什么」
- [ ] 没有提交 `Resources/tools/` 下的二进制（已被 `.gitignore` 排除）
- [ ] 没有提交 `web/data/`、`.venv/`、`.build/` 等临时产物
- [ ] 涉及产物文件名的改动，**同时更新**：
  - `ConversionType.outputSuffix`（Swift 侧）
  - `web/app/catalog.py` 的 `OUTPUT_SUFFIX`（Python 侧）
  - `Scripts/verify_output_suffix.py` 会校验两侧一致
- [ ] 新增 UI 文案，**11 个语言包都要加**（`Scripts/verify_strings.py` 会检查 key 集合）

---

## 代码风格

项目已配置 `.editorconfig`、`.swiftlint.yml`、`ruff.toml`，工具会自动读取。

### Swift

- 4 空格缩进，行长上限 200（项目有大量中文注释）
- **注释写「为什么」**。这个项目的注释密度比一般项目高，这是刻意为之——
  它同时是一份教学材料。比如：

  ```swift
  // v0.6.2 修复：此前用 `iterdir()` 取输入文件，顺序由文件系统目录项
  // 顺序决定，**不保证与上传顺序一致**——合并 PDF 的页序因此在不同
  // 机器 / 不同文件系统上可能不同。
  ```

- 变更历史写在注释里并标注版本号（`v0.x.y 修复：...`），方便后来者追溯
- 公开 API 写文档注释（`///`），说明参数、返回值、抛出的错误

### Python

- 4 空格缩进，行长上限 100
- 类型注解尽量写全（`def f(x: int) -> str:`）
- 只开 `E`（pycodestyle errors）+ `F`（pyflakes）+ `I`（isort）三组 lint，
  **不做自动格式化**——避免产生大量无关 diff

### 通用

- 不要用 `print` 做用户可见输出（桌面版用 `AppLogger`，Web 版用日志）
- 错误信息要能帮用户解决问题，不要只说「失败了」
- 新增依赖前先讨论——桌面端要打进 DMB，依赖体积是硬约束

---

## 新增一种转换类型

这是本项目最常见的贡献场景。以「PDF → 文本」为例：

**1. 定义类型**（`Packages/.../Models/ConversionType.swift`）

```swift
public enum ConversionType: String, CaseIterable, Codable, Identifiable, Sendable {
    // ...
    case pdfToText
}
```

同时更新 `category`、`displayName`、`outputSuffix`、`isAvailableInMVP`。

**2. 实现引擎**（`Packages/.../Engines/` 或 App 层）

```swift
public struct MyEngine: ConversionEngine {
    public let kind: EngineKind = .poppler

    public func supportedTypes() -> Set<ConversionType> {
        [.pdfToText]
    }

    public func convert(context: ConversionContext) async throws -> ConversionResult {
        // 用 context.makeTempOutputURL() 写临时文件，
        // 成功后用 context.commitOutput(temp, to: final) 原子替换
    }
}
```

> ⚠️ **务必用「先写临时文件、成功后原子替换」的流程。**
> 直接写最终路径会在转换失败时把用户原有的产物删掉。

**3. 注册引擎**（`AppViewModel.makeDefaultRegistry()`）

**4. Web 版同步实现**（`web/app/engines.py` + `web/app/catalog.py`）

**5. 两端产物名保持一致** —— 用 `outputSuffix` / `OUTPUT_SUFFIX`，不要各写各的

**6. 跑校验**

```bash
Scripts/verify_all.sh   # 会检查 Swift ↔ Python 的后缀定义是否一致
```

---

## 新增 / 修改翻译

界面支持 11 种语言，语言包有三套独立资产：

| 资产 | 位置 | 条数 | 校验脚本 |
|---|---|---|---|
| 桌面端 | `PDFConverter/Resources/*.lproj/Localizable.strings` | 125 | `Scripts/verify_strings.py` |
| 门面页 | `lang/*.js` | 111 | `Scripts/verify_lang_js.py` |
| Web 版 | `web/static/lang/*.js` | 139 | `Scripts/verify_web_lang.py` |

### 加一条文案

1. 在 `zh-Hans.lproj/Localizable.strings` 里加 key（这是基准语言）
2. **其余 10 个语言包都要加同样的 key** —— 校验脚本会检查 key 集合一致
3. 跑 `Scripts/verify_all.sh` 确认通过

### 只改中文？

可以，但请在 PR 里说明。校验脚本只检查 key 集合与占位符，不检查译文质量。

### 术语口径

跨版本术语有统一基线，见 [`docs/TERMINOLOGY.md`](docs/TERMINOLOGY.md)。
比如 AI 相关术语禁止 `KI` / `IA` 这类异写。

### 改 Web 版语言包

Web 版语言包由 `Scripts/gen_web_lang.py` 生成。**优先改源文件再重新生成**，
而不是直接手改 `web/static/lang/*.js`。

---

## Issue 与 PR

### Issue

用仓库内置的模板：

- **Bug 报告**：`.github/ISSUE_TEMPLATE/bug-report.md` —— 请附上「设置 → 查看日志」的输出
- **功能建议**：`.github/ISSUE_TEMPLATE/feature-request.md`

描述 Bug 时请务必写清：macOS 版本、是否从 Release 安装、相关工具版本
（`pdftoppm -v` / `qpdf --version` / `gs --version`）。

### PR

- 一个 PR 做一件事
- PR 描述里说明**为什么**要改，而不只是「改了什么」
- 如果改了 UI，附一张截图
- 如果改了转换引擎，附上转换前后的文件对比
- CI 会自动跑：本地化校验、单元测试、桌面端编译、Web 版测试

---

## 许可

提交代码即表示你同意以 MIT 许可证授权你的贡献。
