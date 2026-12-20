**🌐 ドキュメント**

<div>
<a href="README.md" title="简体中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">简体中文</a>
<a href="README.zh-TW.md" title="繁體中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">繁體中文</a>
<a href="README.en.md" title="English" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">English</a>
<span title="日本語" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #0071e3; border-radius:12px; font-size:12px; font-weight:700; line-height:18px; color:#ffffff; background-color:#0071e3;">日本語</span>
<a href="README.ko.md" title="한국어" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">한국어</a>
<a href="README.ru.md" title="Русский" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Русский</a>
<a href="README.fr.md" title="Français" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Français</a>
<a href="README.es.md" title="Español" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Español</a>
<a href="README.de.md" title="Deutsch" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Deutsch</a>
<a href="README.pt-BR.md" title="Português" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Português</a>
<a href="README.it.md" title="Italiano" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Italiano</a>
</div>

# PDF Converter

> [!WARNING]
> **⚠️ v0.6.0 以前をお使いですか？ v0.6.1 へすぐにアップグレードしてください**
>
> v0.5.2 の DMG にはパッケージングの不具合があります。同梱の CLI ツールが
> 动态ライブラリの不適切なパスにより起動せず、**PDF→画像・PDF→テキスト・OCR・
> 圧縮機能がすべて使用できません**（結合・分割・暗号化のみ動作します）。
> v0.6.0 で修正されました。
>
> [⬇️ v0.6.1 をダウンロード](https://github.com/blackjaxx/PDFConverter/releases/latest)

**2 つの形態を備えた PDF コンバーター：ネイティブ macOS デスクトップ版 + Web 版、27 種類の変換形式（Web 版は 28 種類）、オフラインで使用可能。**

PDF をドラッグ＆ドロップするだけで、画像、テキスト、Word、Excel、検索可能 PDF、Markdown を書き出せます。デスクトップ版は全工程でネットワークを使いません。

![アプリアイコン](docs/app-icon-preview.png)

![Web 版の画面](docs/web-ui.png)

[![macOS](https://img.shields.io/badge/macOS-13%2B-0071e3?style=flat)](https://www.apple.com/macos/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/blackjaxx/PDFConverter?style=flat)](https://github.com/blackjaxx/PDFConverter/stargazers)
[![Release](https://img.shields.io/github/v/release/blackjaxx/PDFConverter?label=Release&color=blue)](https://github.com/blackjaxx/PDFConverter/releases)

## クイックスタート

**デスクトップ版（macOS 13+）**：[Releases](https://github.com/blackjaxx/PDFConverter/releases) から `.dmg` をダウンロードし、`Applications` フォルダにドラッグして、次を実行します。

```bash
xattr -cr /Applications/PDFConverter.app   # 未署名のアプリから隔離属性を取り除く
```

**Web 版（どの OS でも、コマンド 1 つ）**：

```bash
cd web && docker compose up -d --build
# ブラウザで http://localhost:8000 を開く
```

Docker イメージには Poppler / qpdf / Ghostscript / Tesseract / LibreOffice が同梱されており、そのまま使えます。プロジェクトページ：<https://blackjaxx.github.io/PDFConverter/>

<details>
<summary><b>💡 イメージサイズ：フル版と slim 版</b></summary>

フル版には LibreOffice と Chromium の両方が入っており、Office 変換と HTML → PDF に対応します。PDF だけを取り扱うなら slim 版を使ってください：

```bash
cd web && PDFCONV_DOCKERFILE=Dockerfile.slim docker compose up -d --build
```

| イメージ | サイズ | 対応範囲 |
|---|---|---|
| `web/Dockerfile` | 972 MB | 27 種類の変換すべて |
| `web/Dockerfile.slim` | 323 MB | Office 変換と HTML → PDF を除く |

**649 MB** 節約できます（サイズは CI が実測した値です）。slim 版に追加の設定は不要です — 足りないツールの変換类型は元々 UI に表示されません。

</details>

### Web 版 API

FastAPI に標準で付属する対話式ドキュメントは、コンテナが起動した瞬間から使えます：

| エンドポイント | 内容 |
|---|---|
| `http://localhost:8000/docs` | Swagger UI — 各エンドポイントを直接試せる |
| `http://localhost:8000/redoc` | ReDoc（閲覧向き） |
| `http://localhost:8000/openapi.json` | OpenAPI 仕様（機械可読、他ツール向け） |

```bash
# 仕様を exporting してエンドポイント一覧を見る
curl -s http://localhost:8000/openapi.json | python3 -c "import json,sys; print(*json.load(sys.stdin)['paths'], sep='\n')"

# 変換ジョブを作成（multipart フォーム）
curl -X POST http://localhost:8000/api/jobs \
  -F "files=@input.pdf" \
  -F "type=pdfToPNG" \
  -F 'params={"dpi": "150"}'

# ジョブの状態と成果物を照会
curl http://localhost:8000/api/jobs -H "X-Access-Token: <token>"
```

> ⚠️ **公開デプロイでは必ず `PDFCONV_ACCESS_TOKEN` を設定してください** — 未設定だと誰でも変換サービスを呼び、ディスクを消費できます。

## 2 つの形態

|  | デスクトップ版（SwiftUI） | Web 版（FastAPI + Docker） |
|---|---|---|
| 実行場所 | ローカル | サーバー / NAS / クラウドホスト |
| インターフェース | ネイティブ macOS アプリ | ブラウザー（スマートフォン含む） |
| インストール | DMG をダウンロード | `docker compose up` |
| オフライン | ✅ 完全オフライン | サーバーがオンラインである必要あり |
| 対象 | 個人の日常利用 | チーム / 複数人で共有 |

Web 版は B/S アーキテクチャを移植したもので、変換エンジンはデスクトップ版と 1 対 1 に対応しています。macOS 専用の PDFKit と WebKit は、それぞれ PyMuPDF と Chromium (Playwright) に置き換えられています。Web 版は PWA でもあり、スマートフォンのホーム画面に追加できます。

Web 版は加えて次を提供します。タスクキュー（同時実行数の上限、SSE によるリアルタイムの進捗表示、失敗時の再試行）、種類ごとのパラメータパネル（DPI / ページ範囲 / 圧縮レベル / 透かしのフォントサイズ / OCR 言語のプリセット）、ツールが無い場合にコピーして実行できるインストールコマンド、アクセストークンによる認証。

![ツールボックス](docs/web-toolbox.png)

### Web 版でよく使う環境変数

| 変数 | デフォルト | 説明 |
|------|------|------|
| `DEEPSEEK_API_KEY` | 空 | AI 機能用のサーバー側キー（未設定の場合はフロントエンドでローカル入力） |
| `PDFCONV_ACCESS_TOKEN` | 空 | 設定するとすべての API でトークンを送る必要があります（公開環境への配置では推奨） |
| `PDFCONV_UPLOAD_LIMIT_MB` | 100 | 1 回のアップロードのサイズ上限 |
| `PDFCONV_MAX_CONCURRENT` | 2 | 同時に実行される変換タスクの数 |

API の一覧とセキュリティ強化の推奨事項は **[web/README.md](web/README.md)** を参照してください。

## 機能マトリクス

| 分類 | 対応する形式 | 使用するエンジン |
|------|-----------|-----------|
| PDF → 画像 | PNG / JPEG / TIFF | Poppler（pdftoppm） |
| 画像 → PDF | PNG / JPEG → PDF | PDFKit（システム標準） |
| PDF → テキスト | プレーンテキスト抽出 | Poppler（pdftotext） |
| Office → PDF | Word / Excel / PPT | スマートにフォールバック：Microsoft Office → Apple iWork → LibreOffice |
| PDF → Office | Word / Excel | スマートにフォールバック：Microsoft Office → Apple iWork → LibreOffice |
| HTML → PDF | Web ページを PDF 化 | WebKit（WKWebView） |
| ページ操作 | 結合 / 分割 / 回転 | PDFKit + qpdf |
| 最適化 | PDF 圧縮 | Ghostscript |
| 編集 | 透かしの追加 | PDFKit |
| セキュリティ | 暗号化 / 復号 | qpdf（256-bit AES） |
| OCR | 検索可能 PDF | Tesseract |
| AI | 要約 / 翻訳 / Markdown | DeepSeek Chat API |

> 💡 いずれの機能でもエラーが発生した場合は、明確なエラーメッセージと stderr 全体の詳細が表示されます。設定 → ログ表示から、App 内で直近 500 件のログを確認できます。

> 🌐 **Web 版エンジンの違い**：機能は上表と同じです。ただし、画像→PDF / 結合 / 回転 / 透かし は PyMuPDF で実装
> （macOS 専用の PDFKit の代替）、Office 間の変換はすべて LibreOffice headless を使用します（サーバー側に AppleScript はないため）、
> HTML→PDF には Chromium (Playwright) を使用します。

## 同梱ツール（そのまま使えます）

App Bundle と Docker イメージには次の CLI ツールが同梱されており、**追加のインストールは不要**です。

| ツール | 提供元 | 用途 |
|------|------|------|
| `pdftoppm` / `pdftotext` | Poppler | PDF → 画像 / テキスト |
| `qpdf` | Qpdf | PDF 分割 / 暗号化 / 復号 |
| `gs` | Ghostscript | PDF 圧縮 |
| `tesseract` | Tesseract OCR | 画像 PDF → 検索可能 PDF |
| `tessdata/*` | Tesseract 言語パック | chi_sim / eng など |

次の機能は**ユーザーが実際に使うときにだけ必要**で、アプリが自動で検出してインストールを促します。

| 依存関係 | 必要になる場面 | インストール方法 |
|------|---------|-----------|
| **Microsoft Office 365** | Office → PDF 変換 | 購入済みならそのまま使えます |
| **Apple iWork**（Pages/Numbers/Keynote） | Office → PDF 変換 | システム標準、または App Store から無料でダウンロード |
| **LibreOffice** | 上記 2 つがどちらも入っていない場合 | `brew install --cask libreoffice` |
| **DeepSeek API Key** | AI の要約 / 翻訳 / Markdown | 「設定 → DeepSeek」で入力します |

> 💡 **Office 文書の変換はスマートにフォールバックします**：Microsoft Office → Apple iWork → LibreOffice の順に優先して使います。ほとんどのユーザーは LibreOffice のインストールは不要です。

## パフォーマンス

競合は性能数値を提示しています（Stirling-PDF はメモリ使用量を強調）。本プロジェクトにはベンチマークが一切なく、「1 ページあたり何秒」「メモリはどれくらい」が答えられませんでした。今は再現可能なベンチマークがあります：

```bash
Scripts/bench.sh          # フル実行（10 ページ + 100 ページ）
```

| ベンチマーク | 10 ページ | 100 ページ | ピークメモリ（10 / 100 ページ） | ツール |
|---|---|---|---|---|
| PDF → PNG | 2.38s | 22.62s | 69 / 80 MB | `pdftoppm` |
| 圧縮（ebook プリセット） | 0.28s | 2.05s | 34 / 77 MB | `gs` |
| リニアライズ | 0.03s | 0.04s | 5 / 6 MB | `qpdf` |
| OCR 検索可能 PDF | 15.30s | 未測定¹ | 128 MB | `pdftoppm` + `tesseract` |

> 環境：GitHub Actions macOS runner（macOS 24.6 / arm64 / 3 コア）。処理時間はページ数にほぼ比例します（ページ数 ×10 → 時間 ×9.5）。
> **OCR は決定的なボトルネック**：15.30s のうちラスタライズは 2.26s、ページごとの Tesseract が 13.04s を占めます。
> ¹ OCR は 10 ページサンプルのみ計測しています。100 ページは 2 分超かかり、CI の毎回の実行には重すぎます。
> 「圧縮率 100%」はバグではありません。サンプルはスキャン画像（1 ページ 1 JPEG）なので、Ghostscript がさらに圧縮できる余地はなく、包装し直しただけです。CI は毎回これを実行し結果を artifact として保存するので、数値の推移を比較できます。

## インターフェース言語

翻訳を追加・修正した後は、次のコマンドで 11 言語分のキー集合とプレースホルダーの一致を検証できます：

```bash
python3 Scripts/verify_strings.py
```

ランディングページ（`lang/*.js`、11 言語パック × 111 項目）は別のアセットであり、専用のチェッカーで検証します。キーの集合と順序、重複キー、空の値、URL とプレースホルダーの整合性、そして `AI` 用語（単独表記の `KI` / `IA` は拒否）を確認します：

```bash
python3 Scripts/verify_lang_js.py
```

Web 版（`web/static/lang/*.js`、11 言語パック × 139 項目）は別のスクリプトで検証します：

```bash
python3 Scripts/verify_web_lang.py
```

3 つのアセット（デスクトップ版 / ランディングページ / Web 版）と Xcode の成果物レイアウトをまとめて検証します：

```bash
Scripts/verify_all.sh
```

これらのスクリプトはいずれも成功時は終了コード `0` を返します。用語の基準は [docs/TERMINOLOGY.md](docs/TERMINOLOGY.md) を参照してください。

デスクトップ版は **11 言語**に対応しています。「設定 → インターフェース言語」でいつでも切り替えられ、切り替えると即座に画面が更新され、再起動は不要です。

简体中文 · 繁體中文 · English · 日本語 · 한국어 · Русский · Français · Español · Deutsch · Português · Italiano

選択した言語はローカルに保存され、次回起動時に自動的に復元されます。明示的に選ばない場合はシステム言語に追従し、簡体字・繁体字も自動的に判別します。文言はすべて `PDFConverter/Resources/*.lproj/Localizable.strings`（各 125 項目）に格納されています。翻訳の追加・修正を PR 歓迎します。

## システム要件

| 項目 | 最低バージョン | 推奨バージョン |
|------|---------|-----------|
| OS | macOS 13.0 Ventura | macOS 14 Sonoma 以降 |
| アーキテクチャ | Apple Silicon (M1/M2/M3/M4) | 同左 |
| メモリ | 2 GB RAM | 4 GB+ |
| ディスク容量 | 500 MB | 1 GB（OCR 言語パックを含む） |
| ネットワーク | AI 機能のみ必要（DeepSeek API） | — |

> ⚠️ **現在の Release は Apple Silicon (arm64) のみ対応**です。Intel Mac のユーザーはローカルでビルドする必要があります（「ソースからのビルド」を参照）。

## プライバシーと権限

| 機能 | ネットワークが必要か |
|------|------------|
| PDF / 画像 / テキスト / OCR / Office / ページ操作 / 圧縮 / 暗号化 | ❌ 完全オフライン |
| AI の要約 / 翻訳 / Markdown | ✅ ネットワークが必要（DeepSeek API の呼び出し） |

アプリ自体は**自らネットワークに接続しません**（AI 機能を除く）。テレメトリやデータ収集も一切ありません。AI 機能は**元の PDF をアップロードせず**、抽出したプレーンテキストだけを送信します。

| 権限 | 用途 |
|------|------|
| **ファイルの読み書き**（ユーザーの許可） | 入力する PDF / 画像の選択、出力フォルダーの選択 |
| **外向きのネットワーク通信** | AI 機能が DeepSeek API にアクセスする場合のみ |
| **Keychain へのアクセス** | DeepSeek API Key の保存 |
| **Helper ツールの実行** | Bundle 内の CLI（pdftoppm / qpdf など）の呼び出し |

アプリは**サンドボックスを有効にしていません**（同梱の CLI ツールを実行できるようにするためです）。セキュリティを懸念される場合は、公式の Release からだけ DMG をダウンロードし、出所が不明なバージョンを実行しないでください。

## よくある質問

**Q: ダウンロードして開くと「デベロッパーを検証できません」と表示されますか？**
A: アプリが Apple のコード署名をしていないためです。上記の `xattr -cr` コマンドで隔離属性を解除してください。

**Q: Office 文書の変換で「LibreOffice が見つかりません」とエラーになりますか？**
A: システムに Microsoft Office / iWork / LibreOffice のいずれも入っていないことを示します。いずれか 1 つをインストールしてください。

**Q: OCR の変換結果が文字化けしますか？**
A: 設定の OCR 言語パラメータを確認してください。中国語は `chi_sim`、繁体字は `chi_tra`、英語は `eng`、複数の言語は `+` でつなぎます（例：`chi_sim+eng`）。

**Q: AI 機能が使えませんか？**
A: 「設定 → DeepSeek」で API Key を設定する必要があります。取得先：https://platform.deepseek.com/api_keys

**Q: 起動時にエラーが出たり強制終了したりしますか？**
A: 「設定 → デバッグログ → ログ表示」で直近のエラーを確認するか、macOS の Console.app で subsystem `com.local.pdfconverter` を指定して絞り込んでください。

## ソースからのビルド

> ⚠️ **ソースから実行する前に CLI ツールをインストールする必要があります**。`Resources/tools/` にはリポジトリ内の README の
> プレースホルダーファイルしかありません。実際のツールのバイナリは、CI が DMG を公開するときに `Scripts/bundle-tools.sh` によって App バンドルへ追加されます。
> クローンしてそのまま実行しても、App には同梱ツールがありません。Homebrew でもインストールしていない場合は、
> 起動時に「一部のツールがインストールされていません」と表示され、PDF → 画像 / テキスト、圧縮、暗号化、OCR などの機能がすべて
> 「ローカルツールが見つかりません」エラーになります。これは想定どおりの挙動であり、バグではありません。

```bash
# 1. 開発依存関係をインストール（ソースから実行する場合は必須）
brew install poppler qpdf ghostscript tesseract
# （任意）Office 変換には LibreOffice が必要ですが、OfficeAutomationEngine は
# 既存の Microsoft Office や Apple iWork を優先して試します
brew install --cask libreoffice

# 2. プロジェクトを開く
open PDFConverter.xcodeproj
# Xcode → Product → Run (Cmd+R)

# 3. Core パッケージのユニットテストを実行
cd Packages/PDFConverterCore && swift test

# 4. DMG をパッケージ（ローカル）
./Scripts/bundle-tools.sh && ./Scripts/package-dmg.sh
```

## プロジェクト構成

これは **学習と二次開発** を目的としたオープンソースプロジェクトで、設計が明快でコメントも丁寧なので、Swift / SwiftUI の初心者が macOS アプリの全体像を読み、構造を理解するのに適しています。

```
**層構造**: SwiftUI アプリ層（`PDFConverter`）の下に Swift Package コア（`PDFConverterCore`）があり、CLI ツールとシステム PDFKit フレームワークを駆動します。完全な図は [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) にあります。
```

**中核となる抽象化は差し替え可能なエンジンです**：新しい変換機能を追加するには、`ConversionEngine` を 1 つ実装して `EngineRegistry` に登録するだけでよく、既存のコードを変更する必要はありません。

### コードの歩き方（初心者向けガイド）

| ステップ | ファイル | 学ぶこと |
|------|------|---------|
| 1 | `Packages/PDFConverterCore/.../ConversionType.swift` | 変換形式と分類の enum 設計の理解 |
| 2 | `Packages/PDFConverterCore/.../ConversionEngine.swift` | 中核プロトコル（Context、Result、Error）の理解 |
| 3 | `Packages/PDFConverterCore/.../EngineRegistry.swift` | 依存性注入とエンジン登録の理解 |
| 4 | `Packages/PDFConverterCore/.../JobOrchestrator.swift` | Actor によるタスクスケジューリングのパターンの理解 |
| 5 | お好きな Engine（例：`PDFKitEngine.swift`） | エンジンの具体的な実装の理解 |
| 6 | `PDFConverter/ViewModels/AppViewModel.swift` | MVVM パターンと UI 状態管理の理解 |
| 7 | `PDFConverter/Views/ContentView.swift` | SwiftUI のナビゲーションレイアウトの理解 |
| 8 | `PDFConverter/Services/AI/AppLLMEngine.swift` | AI 統合の流れ（テキスト抽出→API→出力）の理解 |

すべてのソースコードには詳細な日本語コメントが付いています。完全なデータフロー図、重要なパスの解説、6 つのコア設計思想については **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** を参照してください。

### 配布

`v*` 形式の Git タグを push すると、GitHub Actions が自動的にビルドして DMG をアップロードします。

```bash
git tag v0.6.0
git push origin v0.6.0
```

ビルドの流れ：Homebrew の依存関係をインストール → CLI ツールをパッケージ → `xcodebuild build` → `.app` を抽出 → `.dmg` を生成 → Release へアップロード。ワークフローの定義は [.github/workflows/release.yml](.github/workflows/release.yml) にあります。

## ドキュメント

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — 完全な構成、データフロー、設計思想
- [web/README.md](web/README.md) — Web 版 の完全な API 一覧とセキュリティ強化の推奨事項
- [CHANGELOG.md](CHANGELOG.md) — バージョン変更履歴

## フィードバック

変換に失敗したときの報告、新しい機能の提案、バグの報告は Issue でお願いします。

- [バグの報告](https://github.com/blackjaxx/PDFConverter/issues/new?template=bug-report.md)
- [機能の提案](https://github.com/blackjaxx/PDFConverter/issues/new?template=feature-request.md)

## ライセンス

本プロジェクトは [MIT License](LICENSE) で公開しており、学習・研究・二次開発のために利用できます。

同梱の Poppler、qpdf、Ghostscript、Tesseract などのサードパーティ製ツールは、それぞれのオープンソースライセンスに従ってください。LibreOffice は DMG に含まれていません。Office 変換エンジンはまずシステムにある Microsoft Office または Apple iWork を試し、両方が利用できない場合にのみ LibreOffice のインストールを促します。
