**🌐 Documentation**

<div>
<a href="README.md" title="简体中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">简体中文</a>
<a href="README.zh-TW.md" title="繁體中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">繁體中文</a>
<span title="English" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #0071e3; border-radius:12px; font-size:12px; font-weight:700; line-height:18px; color:#ffffff; background-color:#0071e3;">English</span>
<a href="README.ja.md" title="日本語" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">日本語</a>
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
> **⚠️ Using v0.6.0 or earlier? Upgrade to v0.6.1 immediately**
>
> The v0.5.2 DMG has a packaging defect: the bundled CLI tools fail to launch
> because of an incorrect dynamic library path, which breaks **PDF→image,
> PDF→text, OCR and compression** (only merge/split/encryption work).
> v0.6.0 fixes this.
>
> [⬇️ Download v0.6.1](https://github.com/blackjaxx/PDFConverter/releases/latest)

**Dual-form PDF converter: native macOS desktop app + web edition, 27 conversion types (28 in the web edition), works fully offline.**

Drop in a PDF and export images, text, Word, Excel, searchable PDFs, Markdown — the desktop app never touches the network.

![App icon](docs/app-icon-preview.png)

![Web edition interface](docs/web-ui.png)

[![macOS](https://img.shields.io/badge/macOS-13%2B-0071e3?style=flat)](https://www.apple.com/macos/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/blackjaxx/PDFConverter?style=flat)](https://github.com/blackjaxx/PDFConverter/stargazers)
[![Release](https://img.shields.io/github/v/release/blackjaxx/PDFConverter?label=Release&color=blue)](https://github.com/blackjaxx/PDFConverter/releases)

## Why this one

| | **PDF Converter** | Stirling-PDF | LocalPDF |
|---|---|---|---|
| **Shape** | Native macOS desktop app **+** web edition | Web / server only | macOS desktop only |
| **Bundled toolchain** | ✅ Poppler / qpdf / Ghostscript / Tesseract inside 37 MB | ❌ Needs Java and external tools | ⚠️ qpdf only |
| **Fully offline** | ✅ Including AI (can point at a local model) | ⚠️ Must be deployed first | ✅ |
| **AI endpoint** | ✅ Any OpenAI-compatible endpoint, incl. local Ollama | ⚠️ Official cloud + credits | ⚠️ Built-in local model only |
| **Same engine semantics on both ends** | ✅ Locked by cross-platform checks | — | — |
| **Number of features** | 27 | 60+ | 16 |
| **License** | MIT (no paid tier) | MIT + commercial | MIT |

**The difference in three sentences:**

1. **Both shapes are the same codebase.** The desktop app (Swift / PDFKit) and the web edition (Python / PyMuPDF) share one conversion-type catalogue, one output-naming rule and one extension whitelist, locked in sync by cross-platform checks — the same file never comes out with different names on the two ends.
2. **AI can stay entirely on your machine.** The protocol is OpenAI-compatible, so pointing it at a local Ollama runs summaries / translation / PDF→Markdown with the PDF never leaving the host.
3. **The toolchain is self-contained.** The DMG is only 37 MB yet bundles 5 CLI tools, made relocatable (dylib path rewriting plus a hard "clean machine check" gate) — it runs on a Mac without Homebrew installed.

> Stirling-PDF has clearly more features (60+); this project does not try to win on count.
> The trade-off here is deliberate: **every category of tool actually works, instead of merely being listed.**

## Quick Start

**Desktop app (macOS 13+)**: download the `.dmg` from [Releases](https://github.com/blackjaxx/PDFConverter/releases), drag it into `Applications`, then:

```bash
xattr -cr /Applications/PDFConverter.app   # Clear the quarantine flag on the unsigned app
```

**Web edition (any system, one command)**:

```bash
cd web && docker compose up -d --build
# open http://localhost:8000 in your browser
```

The Docker image already bundles Poppler / qpdf / Ghostscript / Tesseract / LibreOffice, so it is ready to use out of the box. Project page: <https://blackjaxx.github.io/PDFConverter/>

<details>
<summary><b>💡 Image size: full vs slim</b></summary>

The full image bundles both LibreOffice and Chromium, which covers Office conversion and HTML → PDF. If you only handle PDFs, use the slim image:

```bash
cd web && PDFCONV_DOCKERFILE=Dockerfile.slim docker compose up -d --build
```

| Image | Size | Coverage |
|---|---|---|
| `web/Dockerfile` | 972 MB | All 27 conversion types |
| `web/Dockerfile.slim` | 323 MB | Without Office conversion and HTML → PDF |

Saves **649 MB** (measured by CI, not estimated). The slim image needs no extra configuration: types whose tools are missing are hidden from the UI anyway.

</details>

### Web API

FastAPI ships interactive docs — they're live as soon as the container is up:

| Endpoint | Content |
|---|---|
| `http://localhost:8000/docs` | Swagger UI, every endpoint is directly callable |
| `http://localhost:8000/redoc` | ReDoc (better for reading) |
| `http://localhost:8000/openapi.json` | OpenAPI spec (machine-readable, for other tools) |

```bash
# Export the spec and see which endpoints exist
curl -s http://localhost:8000/openapi.json | python3 -c "import json,sys; print(*json.load(sys.stdin)['paths'], sep='\n')"

# Create a conversion job (multipart form)
curl -X POST http://localhost:8000/api/jobs \
  -F "files=@input.pdf" \
  -F "type=pdfToPNG" \
  -F 'params={"dpi": "150"}'

# Query job status and outputs
curl http://localhost:8000/api/jobs -H "X-Access-Token: <token>"
```

> ⚠️ **Always set `PDFCONV_ACCESS_TOKEN` for public deployments** — otherwise anyone can call your conversion service and eat your disk.

## Two Forms

|  | Desktop app (SwiftUI) | Web edition (FastAPI + Docker) |
|---|---|---|
| Runs on | Local machine | Server / NAS / cloud host |
| Interface | Native macOS app | Browser (including mobile) |
| Installation | Download the DMG | `docker compose up` |
| Offline | ✅ Fully offline | Requires a reachable server |
| Best for | Personal daily use | Teams / shared multi-user use |

The web edition is a B/S port of the app: its conversion engines map one-to-one to the desktop ones; macOS-only PDFKit and WebKit are replaced by PyMuPDF and Chromium (Playwright) respectively. The web edition is also a PWA and can be installed to a phone's home screen.

The web edition additionally provides: a task queue (concurrency limit, SSE real-time progress, failure retry), per-type parameter panels (DPI / page range / compression level / watermark font size / OCR language presets), copyable install commands when a tool is missing, and access-token authentication.

![Toolbox](docs/web-toolbox.png)

### Common environment variables for the web edition

| Variable | Default | Description |
|------|------|------|
| `DEEPSEEK_API_KEY` | Empty | Server-side key for the AI features (if not set, it is filled in locally on the frontend) |
| `PDFCONV_ACCESS_TOKEN` | Empty | When set, all API requests must carry the token (recommended for public deployments) |
| `PDFCONV_UPLOAD_LIMIT_MB` | 100 | Maximum upload size per request |
| `PDFCONV_MAX_CONCURRENT` | 2 | Number of conversion jobs running at the same time |

See **[web/README.md](web/README.md)** for the full API reference and security hardening recommendations.

## Feature Matrix

| Category | Supported types | Engine used |
|------|-----------|-----------|
| PDF → images | PNG / JPEG / TIFF | Poppler (pdftoppm) |
| Image → PDF | PNG / JPEG → PDF | PDFKit (system native) |
| PDF → text | Plain text extraction | Poppler (pdftotext) |
| Office → PDF | Word / Excel / PPT | Smart fallback: Microsoft Office → Apple iWork → LibreOffice |
| PDF → Office | Word / Excel | Smart fallback: Microsoft Office → Apple iWork → LibreOffice |
| HTML → PDF | Web page to PDF | WebKit (WKWebView) |
| Page operations | Merge / split / rotate | PDFKit + qpdf |
| Optimization | PDF compression | Ghostscript |
| Editing | Add watermark | PDFKit |
| Security | Encrypt / decrypt | qpdf (256-bit AES) |
| OCR | Searchable PDF | Tesseract |
| AI | Summary / translation / Markdown | DeepSeek Chat API |

> 💡 Every failure comes with a clear error message plus the full stderr details. Settings → View Logs shows the most recent 500 log entries inside the app.

> 🌐 **Engine differences in the web edition**: the feature set matches the table above; image→PDF / merge / rotate / watermark are implemented by PyMuPDF
> (replacing macOS-only PDFKit), Office conversions all go through LibreOffice headless (no AppleScript on the server),
> and HTML→PDF uses Chromium (Playwright).

## Built-in Tools (Ready to Use)

The app bundle and the Docker image bundle the following CLI tools, **no extra installation needed**:

| Tool | Source | Purpose |
|------|------|------|
| `pdftoppm` / `pdftotext` | Poppler | PDF → images / text |
| `qpdf` | Qpdf | PDF split / encrypt / decrypt |
| `gs` | Ghostscript | PDF compression |
| `tesseract` | Tesseract OCR | Image PDF → searchable PDF |
| `tessdata/*` | Tesseract language packs | chi_sim / eng, etc. |

The following features are **only needed when you actually use them**; the app detects them automatically and prompts you to install:

| Dependency | When needed | How to install |
|------|---------|-----------|
| **Microsoft Office 365** | Office → PDF conversion | Used automatically if you already own it |
| **Apple iWork** (Pages/Numbers/Keynote) | Office → PDF conversion | Bundled with the system or free on the App Store |
| **LibreOffice** | When neither of the two above is installed | `brew install --cask libreoffice` |
| **DeepSeek API Key** | AI summary / translation / Markdown | Enter it under "Settings → DeepSeek" |

> 💡 **Office document conversion uses a smart fallback**: Microsoft Office is tried first, then Apple iWork, and finally LibreOffice. The vast majority of users never need to install LibreOffice.

## Performance

Competitors publish performance numbers (Stirling-PDF highlights memory usage); this project had no benchmark at all, so "how long per page" and "how much memory" had no answer. Now there is a reproducible benchmark:

```bash
Scripts/bench.sh          # full run (10 pages + 100 pages)
```

| Benchmark | 10 pages | 100 pages | Peak memory (10 / 100 pages) | Tool |
|---|---|---|---|---|
| PDF → PNG | 2.38s | 22.62s | 69 / 80 MB | `pdftoppm` |
| Compression (ebook preset) | 0.28s | 2.05s | 34 / 77 MB | `gs` |
| Linearization | 0.03s | 0.04s | 5 / 6 MB | `qpdf` |
| OCR searchable PDF | 15.30s | not measured¹ | 128 MB | `pdftoppm` + `tesseract` |

> Environment: GitHub Actions macOS runner (macOS 24.6 / arm64 / 3 cores). Runtime scales **near-linearly** with page count (×10 pages → ×9.5 time).
> **OCR is the bottleneck by far**: of the 15.30s, rasterization takes only 2.26s and per-page Tesseract accounts for 13.04s.
> ¹ OCR is measured on the 10-page sample only: 100 pages takes over two minutes, which doesn't belong in every CI run.
> "100% compression ratio" is not a bug: the sample is a scan (one JPEG per page), so Ghostscript has nothing left to squeeze — it just repackages it. Every CI run repeats this and stores the table as an artifact, so the numbers are diffable over time.

## Interface Language

Modify or add translations, then verify that the key set and placeholders are consistent across all 11 locale files:

```bash
python3 Scripts/verify_strings.py
```

The landing page (`lang/*.js` — 11 language packs × 111 entries) is a separate asset and has its own checker. It verifies the key set **and order**, duplicate keys, empty values, URL and placeholder consistency, plus the `AI` terminology (standalone `KI` / `IA` spellings are rejected):

```bash
python3 Scripts/verify_lang_js.py
```

The web edition (`web/static/lang/*.js` — 11 language packs × 139 entries) is checked by a third script:

```bash
python3 Scripts/verify_web_lang.py
```

Verify all three asset sets (desktop app / landing page / web edition) and the Xcode product layout in one go:

```bash
Scripts/verify_all.sh
```

All of these scripts exit with code `0` on success; see [docs/TERMINOLOGY.md](docs/TERMINOLOGY.md) for the shared terminology baseline.

The desktop app supports **11 interface languages**. Switch at any time under *Settings → Interface Language* — the UI updates instantly, no restart needed.

Simplified Chinese · Traditional Chinese · English · 日本語 · 한국어 · Русский · Français · Español · Deutsch · Português · Italiano

Your choice is stored locally and restored on the next launch. Without an explicit choice, the app follows the system language (distinguishing Simplified and Traditional Chinese automatically). All copy lives in `PDFConverter/Resources/*.lproj/Localizable.strings` — 125 entries per locale. Pull requests to add or correct a translation are welcome.

## System Requirements

| Item | Minimum | Recommended |
|------|---------|-----------|
| Operating system | macOS 13.0 Ventura | macOS 14 Sonoma or newer |
| Architecture | Apple Silicon (M1/M2/M3/M4) | Same |
| Memory | 2 GB RAM | 4 GB+ |
| Disk space | 500 MB | 1 GB (including OCR language packs) |
| Network | Only for AI features (DeepSeek API) | — |

> ⚠️ **The current Release only supports Apple Silicon (arm64)**. Intel Mac users need to build from source locally (see "Building from Source" below).

## Privacy and Permissions

| Feature | Needs network |
|------|------------|
| PDF / images / text / OCR / Office / page operations / compression / encryption | ❌ Fully offline |
| AI summary / translation / Markdown | ✅ Needs network (calls the DeepSeek API) |

The app itself **never reaches out to the network on its own** (except for the AI features) and collects no telemetry and no data. The AI features **do not upload the original PDF**; they only send the extracted plain text.

| Permission | Purpose |
|------|------|
| **File read/write** (user-authorized) | Choose the input PDF / images, choose the output folder |
| **Outbound network** | AI features only, to reach the DeepSeek API |
| **Keychain access** | Store the DeepSeek API key |
| **Helper tool execution** | Run the bundled CLIs (pdftoppm / qpdf, etc.) |

The app is **not sandboxed** (the sandbox is disabled so that the bundled CLI tools can run). If you have security concerns, download the DMG only from the official Release and do not run builds from unknown sources.

## FAQ

**Q: "Cannot verify developer" when opening the downloaded app?**
A: Because the app is not code-signed by Apple. Run the `xattr -cr` command above to clear the quarantine flag.

**Q: Office document conversion fails with "LibreOffice not found"?**
A: It means none of Microsoft Office / iWork / LibreOffice is installed on your system. Installing any one of them is enough.

**Q: OCR output comes out garbled?**
A: Check the OCR language parameter in the settings. Use `chi_sim` for Simplified Chinese, `chi_tra` for Traditional Chinese, `eng` for English, and join several languages with `+` (e.g. `chi_sim+eng`).

**Q: AI features do not work?**
A: You need to configure an API key under "Settings → DeepSeek". Request one at: https://platform.deepseek.com/api_keys

**Q: The app crashes or reports an error at launch?**
A: Open "Settings → Debug Logs → View Logs" to see the recent errors, or filter by subsystem `com.local.pdfconverter` in macOS Console.app.

## Building from Source

> ⚠️ **The CLI tools must be installed before running from source**. `Resources/tools/` contains only a README
> placeholder file in the repository — the real tool binaries are packaged into the app bundle by `Scripts/bundle-tools.sh` when CI publishes the DMG.
> If you clone and run it directly, the app has no bundled tools; and if they are not installed via Homebrew on your machine either,
> it will report "some tools are not installed" at launch, and PDF → images / text, compression, encryption, OCR and similar features
> will all fail with a "local tool not found" error. This is expected behavior, not a bug.

```bash
# 1. Install dev dependencies (required when running from source)
brew install poppler qpdf ghostscript tesseract
# (optional) Office conversion needs LibreOffice, but OfficeAutomationEngine
# will first try an existing Microsoft Office or Apple iWork install
brew install --cask libreoffice

# 2. Open the project
open PDFConverter.xcodeproj
# Xcode → Product → Run (Cmd+R)

# 3. Run the Core package unit tests
cd Packages/PDFConverterCore && swift test

# 4. Package the DMG (local)
./Scripts/bundle-tools.sh && ./Scripts/package-dmg.sh
```

## Project Architecture

This is an open-source project aimed at **learning and further development**: the design is clear and thoroughly commented, which makes it well suited for Swift / SwiftUI beginners to read and understand the complete architecture of a macOS app.

```
**Layered architecture**: a SwiftUI app layer (`PDFConverter`) on top of a Swift Package core (`PDFConverterCore`), which drives CLI tools and the system PDFKit framework. The full diagram is in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
```

**The core abstraction is a pluggable engine**: to add a new conversion capability, you only need to implement a `ConversionEngine` and register it in `EngineRegistry`, with no changes to the existing code.

### Code Navigation (Beginner's Guide)

| Step | File | Learning goal |
|------|------|---------|
| 1 | `Packages/PDFConverterCore/.../ConversionType.swift` | Understand the enum design for conversion types and categories |
| 2 | `Packages/PDFConverterCore/.../ConversionEngine.swift` | Understand the core protocol: Context, Result, Error |
| 3 | `Packages/PDFConverterCore/.../EngineRegistry.swift` | Understand dependency injection and engine registration |
| 4 | `Packages/PDFConverterCore/.../JobOrchestrator.swift` | Understand the Actor-based job scheduling pattern |
| 5 | Any engine (e.g. `PDFKitEngine.swift`) | Understand the concrete implementation of an engine |
| 6 | `PDFConverter/ViewModels/AppViewModel.swift` | Understand the MVVM pattern and UI state management |
| 7 | `PDFConverter/Views/ContentView.swift` | Understand the SwiftUI navigation layout |
| 8 | `PDFConverter/Services/AI/AppLLMEngine.swift` | Understand the AI integration flow (text extraction → API → output) |

All source files include detailed Chinese comments. See **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** for the complete data flow diagram, an explanation of the key paths, and the 6 core design ideas.

### Distribution

Pushing a Git tag in the `v*` format is enough to trigger GitHub Actions to build and upload the DMG automatically:

```bash
git tag v0.6.0
git push origin v0.6.0
```

Build pipeline: install Homebrew dependencies → bundle the CLI tools → `xcodebuild build` → extract the `.app` → generate the `.dmg` → upload to the Release. The workflow is defined in [.github/workflows/release.yml](.github/workflows/release.yml).

## Documentation

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — Full architecture, data flow, and design ideas
- [web/README.md](web/README.md) — Complete API reference for the web edition and security hardening recommendations
- [CHANGELOG.md](CHANGELOG.md) — Release changelog

## Feedback

If you run into a failed conversion, want to suggest a new feature, or want to report a bug, feel free to open an issue:

- [Bug report](https://github.com/blackjaxx/PDFConverter/issues/new?template=bug-report.md)
- [Feature request](https://github.com/blackjaxx/PDFConverter/issues/new?template=feature-request.md)

## License

This project is released under the [MIT License](LICENSE), for learning, research, and further development.

The bundled third-party tools — Poppler, qpdf, Ghostscript, Tesseract, etc. — are subject to their own open-source licenses. LibreOffice is not included in the DMG; the Office conversion engine first tries Microsoft Office or Apple iWork if either is already installed on the system, and only prompts you to install LibreOffice when neither is available.
