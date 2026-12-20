**🌐 문서 언어**

<div>
<a href="README.md" title="简体中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">简体中文</a>
<a href="README.zh-TW.md" title="繁體中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">繁體中文</a>
<a href="README.en.md" title="English" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">English</a>
<a href="README.ja.md" title="日本語" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">日本語</a>
<span title="한국어" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #0071e3; border-radius:12px; font-size:12px; font-weight:700; line-height:18px; color:#ffffff; background-color:#0071e3;">한국어</span>
<a href="README.ru.md" title="Русский" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Русский</a>
<a href="README.fr.md" title="Français" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Français</a>
<a href="README.es.md" title="Español" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Español</a>
<a href="README.de.md" title="Deutsch" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Deutsch</a>
<a href="README.pt-BR.md" title="Português" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Português</a>
<a href="README.it.md" title="Italiano" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Italiano</a>
</div>

# PDF Converter

> [!WARNING]
> **⚠️ v0.6.0 이하를 사용하고 계신가요? v0.6.1으로 즉시 업그레이드하세요**
>
> v0.5.2 DMG에는 패키징 결함이 있습니다. 내장된 CLI 도구가 동적 라이브러리
> 경로 오류로 실행되지 않아 **PDF→이미지, PDF→텍스트, OCR, 압축 기능이 모두
> 동작하지 않습니다** (병합/분할/암호화만 동작). v0.6.0에서 수정되었습니다.
>
> [⬇️ v0.6.1 다운로드](https://github.com/blackjaxx/PDFConverter/releases/latest)

**두 가지 형태를 제공하는 PDF 변환기: 네이티브 macOS 데스크톱 버전 + Web 버전, 27가지 변환 유형(Web 버전은 28가지), 오프라인 사용 가능.**

PDF를 끌어다 놓기만 하면 이미지, 텍스트, Word, Excel, 검색 가능한 PDF, Markdown로 내보낼 수 있습니다. 데스크톱 버전은 내내 네트워크에 연결하지 않습니다.

![앱 아이콘](docs/app-icon-preview.png)

![Web 버전 화면](docs/web-ui.png)

[![macOS](https://img.shields.io/badge/macOS-13%2B-0071e3?style=flat)](https://www.apple.com/macos/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/blackjaxx/PDFConverter?style=flat)](https://github.com/blackjaxx/PDFConverter/stargazers)
[![Release](https://img.shields.io/github/v/release/blackjaxx/PDFConverter?label=Release&color=blue)](https://github.com/blackjaxx/PDFConverter/releases)

## 빠른 시작

**데스크톱 버전(macOS 13+)**: [Releases](https://github.com/blackjaxx/PDFConverter/releases)에서 `.dmg`를 내려받고 `Applications` 폴더로 끌어다 놓은 다음:

```bash
xattr -cr /Applications/PDFConverter.app   # 서명되지 않은 앱의 격리 속성 제거
```

**Web 버전(어떤 OS에서도, 명령 한 줄)**:

```bash
cd web && docker compose up -d --build
# 브라우저에서 http://localhost:8000 열기
```

Docker 이미지에는 Poppler / qpdf / Ghostscript / Tesseract / LibreOffice가 이미 들어 있어 바로 사용할 수 있습니다. 프로젝트 페이지: <https://blackjaxx.github.io/PDFConverter/>

<details>
<summary><b>💡 이미지 크기: 풀 버전 vs 슬림 버전</b></summary>

풀 버전에는 LibreOffice와 Chromium이 모두 들어가 있어 Office 변환과 HTML → PDF를 지원합니다. PDF만 다룬다면 슬림 버전을 쓰세요:

```bash
cd web && PDFCONV_DOCKERFILE=Dockerfile.slim docker compose up -d --build
```

| 이미지 | 크기 | 지원 범위 |
|---|---|---|
| `web/Dockerfile` | 972 MB | 27가지 변환 타입 전부 |
| `web/Dockerfile.slim` | 323 MB | Office 변환과 HTML → PDF 제외 |

**649 MB**를 절약합니다(크기는 CI가 실제로 측정한 값). 슬림 버전은 별도 설정이 필요 없습니다 — 도구가 없는 변환 타입은 원래 UI에 보이지 않습니다.

</details>

### Web API

FastAPI에 기본으로 포함된 대화형 문서는 컨테이너가 뜨는 즉시 쓸 수 있습니다:

| 엔드포인트 | 내용 |
|---|---|
| `http://localhost:8000/docs` | Swagger UI — 모든 엔드포인트를 바로 호출해 볼 수 있음 |
| `http://localhost:8000/redoc` | ReDoc(읽기에 적합) |
| `http://localhost:8000/openapi.json` | OpenAPI 명세(기계 판독용, 다른 도구 연동) |

```bash
# 명세를 내보내어 엔드포인트 목록 확인
curl -s http://localhost:8000/openapi.json | python3 -c "import json,sys; print(*json.load(sys.stdin)['paths'], sep='\n')"

# 변환 작업 생성(multipart 폼)
curl -X POST http://localhost:8000/api/jobs \
  -F "files=@input.pdf" \
  -F "type=pdfToPNG" \
  -F 'params={"dpi": "150"}'

# 작업 상태와 결과 조회
curl http://localhost:8000/api/jobs -H "X-Access-Token: <token>"
```

> ⚠️ **공개 배포라면 반드시 `PDFCONV_ACCESS_TOKEN`을 설정하세요** — 설정하지 않으면 누구나 변환 서비스를 호출해 디스크를 소비할 수 있습니다.

## 두 가지 형태

|  | 데스크톱 버전(SwiftUI) | Web 버전(FastAPI + Docker) |
|---|---|---|
| 실행 위치 | 내 컴퓨터 | 서버 / NAS / 클라우드 호스트 |
| 인터페이스 | 네이티브 macOS 앱 | 브라우저(스마트폰 포함) |
| 설치 | DMG 내려받기 | `docker compose up` |
| 오프라인 | ✅ 완전 오프라인 | 서버가 온라인이어야 함 |
| 적합한 대상 | 개인의 일상 사용 | 팀 / 여러 명이 함께 사용 |

Web 버전은 B/S 아키텍처를 옮겨 만든 버전으로, 변환 엔진은 데스크톱 버전과 1:1로 대응합니다. macOS 전용인 PDFKit과 WebKit은 각각 PyMuPDF과 Chromium (Playwright)으로 대체됩니다. Web 버전은 PWA이기도 하며 휴대폰 홈 화면에 설치할 수 있습니다.

Web 버전은 다음 기능도 추가로 제공합니다. 작업 큐(동시 실행 수 제한, SSE 실시간 진행 상황, 실패 시 재시도), 유형별 매개변수 패널(DPI / 페이지 범위 / 압축 수준 / 워터마크 글자 크기 / OCR 언어 프리셋), 도구가 없을 때 그대로 복사해 실행할 수 있는 설치 명령, 액세스 토큰 인증.

![도구 상자](docs/web-toolbox.png)

### Web 버전에서 자주 쓰는 환경 변수

| 변수 | 기본값 | 설명 |
|------|------|------|
| `DEEPSEEK_API_KEY` | 비어 있음 | AI 기능용 서버 측 키(설정하지 않으면 프런트엔드에서 로컬로 입력) |
| `PDFCONV_ACCESS_TOKEN` | 비어 있음 | 설정하면 모든 API 요청에 토큰을 포함해야 함(공인 환경에 배포할 때 권장) |
| `PDFCONV_UPLOAD_LIMIT_MB` | 100 | 한 번에 올릴 수 있는 최대 크기 |
| `PDFCONV_MAX_CONCURRENT` | 2 | 동시에 실행되는 변환 작업 수 |

전체 API 목록과 보안 강화 권장 사항은 **[web/README.md](web/README.md)**를 참고하세요.

## 기능 매트릭스

| 분류 | 지원 유형 | 사용하는 엔진 |
|------|-----------|-----------|
| PDF → 이미지 | PNG / JPEG / TIFF | Poppler (pdftoppm) |
| 이미지 → PDF | PNG / JPEG → PDF | PDFKit (시스템 기본 제공) |
| PDF → 텍스트 | 일반 텍스트 추출 | Poppler (pdftotext) |
| Office → PDF | Word / Excel / PPT | 스마트 폴백: Microsoft Office → Apple iWork → LibreOffice |
| PDF → Office | Word / Excel | 스마트 폴백: Microsoft Office → Apple iWork → LibreOffice |
| HTML → PDF | 웹 페이지를 PDF로 변환 | WebKit (WKWebView) |
| 페이지 작업 | 병합 / 분할 / 회전 | PDFKit + qpdf |
| 최적화 | PDF 압축 | Ghostscript |
| 편집 | 워터마크 추가 | PDFKit |
| 보안 | 암호화 / 복호화 | qpdf (256-bit AES) |
| OCR | 검색 가능한 PDF | Tesseract |
| AI | 요약 / 번역 / Markdown | DeepSeek Chat API |

> 💡 어떤 기능에서든 오류가 나면 분명한 오류 메시지와 stderr 전체 내용을 함께 보여 줍니다. 설정 → 로그 보기에서 앱 안의 최근 500개 로그를 확인할 수 있습니다.

> 🌐 **Web 버전 엔진 차이**: 기능은 위 표와 같습니다. 다만 이미지→PDF / 병합 / 회전 / 워터마크는 PyMuPDF로 구현했습니다
> (macOS 전용 PDFKit를 대체), Office 상호 변환은 모두 LibreOffice headless를 사용합니다(서버 쪽에는 AppleScript이 없음),
> HTML→PDF에는 Chromium (Playwright)을 사용합니다.

## 내장 도구(바로 사용 가능)

App Bundle과 Docker 이미지에는 다음 CLI 도구가 함께 들어 있어 **추가 설치가 필요 없습니다**:

| 도구 | 출처 | 용도 |
|------|------|------|
| `pdftoppm` / `pdftotext` | Poppler | PDF → 이미지 / 텍스트 |
| `qpdf` | Qpdf | PDF 분할 / 암호화 / 복호화 |
| `gs` | Ghostscript | PDF 압축 |
| `tesseract` | Tesseract OCR | 이미지 PDF → 검색 가능한 PDF |
| `tessdata/*` | Tesseract 언어 팩 | chi_sim / eng 등 |

다음 기능은 **사용자가 실제로 사용할 때만 필요**하며, 앱이 자동으로 확인하고 설치를 안내합니다.

| 의존성 | 필요한 경우 | 설치 방법 |
|------|---------|-----------|
| **Microsoft Office 365** | Office → PDF 변환 | 이미 구매했다면 그대로 사용됩니다 |
| **Apple iWork**(Pages/Numbers/Keynote) | Office → PDF 변환 | 기본 제공되거나 App Store에서 무료로 내려받기 |
| **LibreOffice** | 위 두 가지가 모두 없을 때 | `brew install --cask libreoffice` |
| **DeepSeek API Key** | AI 요약 / 번역 / Markdown | “설정 → DeepSeek”에서 입력합니다 |

> 💡 **Office 문서 변환은 스마트 폴백을 사용합니다**: Microsoft Office → Apple iWork → LibreOffice 순으로 우선 사용합니다. 대부분의 사용자는 LibreOffice를 설치할 필요가 없습니다.

## 성능

경쟁 제품들은 성능 수치를 제시합니다(Stirling-PDF는 메모리 사용량을 강조). 이 프로젝트에는 벤치마크가 전혀 없어서 '페이지당 몇 초', '메모리는 얼마' 물에 답할 수 없었습니다. 이제 재현 가능한 벤치마크가 있습니다:

```bash
Scripts/bench.sh          # 전체 실행(10페이지 + 100페이지)
```

| 벤치마크 | 10페이지 | 100페이지 | 최대 메모리(10 / 100페이지) | 도구 |
|---|---|---|---|---|
| PDF → PNG | 2.38s | 22.62s | 69 / 80 MB | `pdftoppm` |
| 압축(ebook 프리셋) | 0.28s | 2.05s | 34 / 77 MB | `gs` |
| 리니얼라이즈 | 0.03s | 0.04s | 5 / 6 MB | `qpdf` |
| OCR 검색 가능 PDF | 15.30s | 미측정¹ | 128 MB | `pdftoppm` + `tesseract` |

> 환경: GitHub Actions macOS 러너(macOS 24.6 / arm64 / 3코어). 처리 시간은 페이지 수에 거의 비례합니다(페이지 ×10 → 시간 ×9.5).
> **OCR이 압도적인 병목**: 15.30초 중 래스터화는 2.26초, 페이지별 Tesseract가 13.04초를 차지합니다.
> ¹ OCR은 10페이지 샘플만 측정합니다. 100페이지는 2분 넘게 걸려 매번 CI에 넣기엔 부담스럽습니다.
> '압축률 100%'는 버그가 아닙니다. 샘플이 스캔 이미지(페이지당 JPEG 한 장)라 Ghostscript가 더 줄일 여지가 없고, 다시 포장했을 뿐입니다. CI가 매번 실행해 결과를 artifact로 남기므로 수치 추이를 비교할 수 있습니다.

## 인터페이스 언어

번역을 추가하거나 수정한 뒤 다음 명령으로 11개 언어팩의 키 집합과 자리 표시자가 일치하는지 검증할 수 있습니다:

```bash
python3 Scripts/verify_strings.py
```

랜딩 페이지(`lang/*.js`, 11개 언어팩 × 111개 항목)는 별개의 자산이며, 별도의 검사기로 검증합니다. 키 집합과 순서, 중복 키, 빈 값, URL 및 자리 표시자 일치 여부, 그리고 `AI` 용어(단독 표기 `KI` / `IA`는 거부)를 확인합니다:

```bash
python3 Scripts/verify_lang_js.py
```

Web 버전 (`web/static/lang/*.js`, 11개 언어팩 × 139개 항목)은 별도 스크립트로 검증합니다:

```bash
python3 Scripts/verify_web_lang.py
```

세 가지 자산(데스크톱 버전 / 랜딩 페이지 / Web 버전)과 Xcode 산출물 레이아웃을 한 번에 검증합니다:

```bash
Scripts/verify_all.sh
```

이 스크립트들은 모두 성공 시 종료 코드 `0`을 반환하며, 용어 기준은 [docs/TERMINOLOGY.md](docs/TERMINOLOGY.md)를 참고하세요.

데스크톱 앱은 **11개 인터페이스 언어**를 지원합니다. *설정 → 인터페이스 언어*에서 언제든지 전환할 수 있으며, 전환하면 즉시 화면이 갱신되어 재시작이 필요 없습니다.

简体中文 · 繁體中文 · English · 日本語 · 한국어 · Русский · Français · Español · Deutsch · Português · Italiano

선택한 언어는 로컬에 저장되어 다음 실행 시 자동으로 복원됩니다. 명시적으로 선택하지 않으면 시스템 언어를 따르며, 중국어 간체·번체를 자동으로 구분합니다. 모든 문구는 `PDFConverter/Resources/*.lproj/Localizable.strings`에 각 125개 항목으로 저장되어 있으며, 번역 추가·수정 PR을 환영합니다.

## 시스템 요구 사항

| 항목 | 최소 버전 | 권장 버전 |
|------|---------|-----------|
| 운영 체제 | macOS 13.0 Ventura | macOS 14 Sonoma 이상 |
| 아키텍처 | Apple Silicon (M1/M2/M3/M4) | 동일 |
| 메모리 | 2 GB RAM | 4 GB+ |
| 디스크 공간 | 500 MB | 1 GB (OCR 언어 팩 포함) |
| 네트워크 | AI 기능에서만 필요(DeepSeek API) | — |

> ⚠️ **현재 Release는 Apple Silicon (arm64)만 지원합니다.** Intel Mac 사용자는 로컬에서 빌드해야 합니다(아래 “소스에서 빌드” 참고).

## 개인정보 보호와 권한

| 기능 | 인터넷 연결 필요 여부 |
|------|------------|
| PDF / 이미지 / 텍스트 / OCR / Office / 페이지 작업 / 압축 / 암호화 | ❌ 완전 오프라인 |
| AI 요약 / 번역 / Markdown | ✅ 인터넷 연결 필요(DeepSeek API 호출) |

앱은 스스로 인터넷에 연결하지 않으며**(AI 기능 제외)**, 텔레메트리와 데이터 수집도 전혀 없습니다. AI 기능은 **원본 PDF를 올리지 않고** 추출한 일반 텍스트만 보냅니다.

| 권한 | 용도 |
|------|------|
| **파일 읽기/쓰기**(사용자 승인) | 입력할 PDF / 이미지 선택, 출력 폴더 선택 |
| **외부 네트워크 연결** | AI 기능이 DeepSeek API에 접근할 때만 |
| **Keychain 접근** | DeepSeek API Key 저장 |
| **Helper 도구 실행** | 번들 안의 CLI 호출(pdftoppm / qpdf 등) |

앱은 **샌드박스를 사용하지 않습니다**(번들에 들어 있는 CLI 도구를 실행할 수 있도록 하기 위해서입니다). 보안이 걱정된다면 공식 Release에서만 DMG를 내려받고, 출처가 분명하지 않은 버전은 실행하지 마세요.

## 자주 묻는 질문

**Q: 내려받은 뒤 열면 "개발자를 확인할 수 없습니다"라는 메시지가 뜨나요?**
A: 앱이 Apple 코드 서명을 받지 않았기 때문입니다. 위의 `xattr -cr` 명령으로 격리 속성을 해제하면 됩니다.

**Q: Office 문서 변환 중 "LibreOffice를 찾을 수 없습니다" 오류가 발생하나요?**
A: 시스템에 Microsoft Office / iWork / LibreOffice 중 어느 것도 설치되어 있지 않다는 뜻입니다. 셋 중 하나만 설치하면 됩니다.

**Q: OCR 변환 결과가 깨져서 나오나요?**
A: 설정의 OCR 언어 매개변수를 확인하세요. 중국어는 `chi_sim`, 번체 중국어는 `chi_tra`, 영어는 `eng`, 여러 언어는 `+`로 연결합니다(예: `chi_sim+eng`).

**Q: AI 기능이 동작하지 않나요?**
A: “설정 → DeepSeek”에서 API Key를 설정해야 합니다. 신청 주소: https://platform.deepseek.com/api_keys

**Q: 앱이 시작할 때 오류가 나거나 바로 종료되나요?**
A: “설정 → 디버그 로그 → 로그 보기”에서 최근 오류를 확인하거나, macOS Console.app에서 subsystem `com.local.pdfconverter`로 걸러 보세요.

## 소스에서 빌드하기

> ⚠️ **소스에서 실행하기 전에 CLI 도구를 설치해야 합니다.** `Resources/tools/`에는 저장소에 README 자리 표시자
> 파일만 들어 있습니다. 실제 도구 바이너리는 CI가 DMG를 배포할 때 `Scripts/bundle-tools.sh`가 App 번들에 넣습니다.
> 바로 복제해 실행하면 App에 도구가 들어 있지 않고, 컴퓨터에도 Homebrew로 설치하지 않았다면
> 시작하자마자 "일부 도구가 설치되지 않았습니다"라는 안내가 뜨고, PDF → 이미지 / 텍스트, 압축, 암호화, OCR 등의 기능이 모두
> "로컬 도구를 찾을 수 없습니다" 오류를 냅니다. 이는 의도된 동작이며 버그가 아닙니다.

```bash
# 1. 개발 의존성 설치 (소스에서 실행할 때 필수)
brew install poppler qpdf ghostscript tesseract
# (선택) Office 변환에는 LibreOffice가 필요하지만 OfficeAutomationEngine은
# 기존 Microsoft Office 또는 Apple iWork를 먼저 시도합니다
brew install --cask libreoffice

# 2. 프로젝트 열기
open PDFConverter.xcodeproj
# Xcode → Product → Run (Cmd+R)

# 3. Core 패키지 단위 테스트 실행
cd Packages/PDFConverterCore && swift test

# 4. DMG 패키징 (로컬)
./Scripts/bundle-tools.sh && ./Scripts/package-dmg.sh
```

## 프로젝트 구조

이 프로젝트는 **학습과 2차 개발**을 위한 오픈소스 프로젝트로, 설계가 명확하고 주석이 꼼꼼해서 Swift / SwiftUI 입문자가 macOS 앱의 전체 구조를 읽고 이해하기 좋습니다.

```
**계층형 아키텍처**: SwiftUI 앱 계층(`PDFConverter`) 위에 Swift Package 코어(`PDFConverterCore`)가 있고, CLI 도구와 시스템 PDFKit 프레임워크를 구동합니다. 전체 다이어그램은 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)에 있습니다.
```

**핵심 추상화는 교체 가능한 엔진입니다**: 새로운 변환 기능을 추가하려면 `ConversionEngine` 하나를 구현해 `EngineRegistry`에 등록하면 되고, 기존 코드를 바꿀 필요가 없습니다.

### 코드 탐색(입문자 가이드)

| 단계 | 파일 | 학습 목표 |
|------|------|---------|
| 1 | `Packages/PDFConverterCore/.../ConversionType.swift` | 변환 유형과 분류의 enum 설계 이해 |
| 2 | `Packages/PDFConverterCore/.../ConversionEngine.swift` | 핵심 프로토콜(Context, Result, Error) 이해 |
| 3 | `Packages/PDFConverterCore/.../EngineRegistry.swift` | 의존성 주입과 엔진 등록 이해 |
| 4 | `Packages/PDFConverterCore/.../JobOrchestrator.swift` | Actor 기반 작업 스케줄링 패턴 이해 |
| 5 | 원하는 엔진 하나(예: `PDFKitEngine.swift`) | 엔진의 구체적인 구현 이해 |
| 6 | `PDFConverter/ViewModels/AppViewModel.swift` | MVVM 패턴과 UI 상태 관리 이해 |
| 7 | `PDFConverter/Views/ContentView.swift` | SwiftUI 내비게이션 레이아웃 이해 |
| 8 | `PDFConverter/Services/AI/AppLLMEngine.swift` | AI 통합 흐름(텍스트 추출→API→출력) 이해 |

모든 소스 코드에는 자세한 한국어 주석이 들어 있습니다. 전체 데이터 흐름 다이어그램, 주요 경로 설명, 핵심 설계 철학 6가지는 **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**를 참고하세요.

### 배포

`v*` 형식의 Git 태그를 push하면 GitHub Actions가 자동으로 빌드해 DMG를 올립니다.

```bash
git tag v0.6.0
git push origin v0.6.0
```

빌드 순서: Homebrew 의존성 설치 → CLI 도구 패키징 → `xcodebuild build` → `.app` 추출 → `.dmg` 생성 → Release 업로드. 워크플로 정의는 [.github/workflows/release.yml](.github/workflows/release.yml)에 있습니다.

## 문서

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — 전체 구조, 데이터 흐름, 설계 철학
- [web/README.md](web/README.md) — Web 버전의 전체 API 목록과 보안 강화 권장 사항
- [CHANGELOG.md](CHANGELOG.md) — 버전 변경 이력

## 피드백

변환이 실패했을 때, 새 기능을 제안하고 싶을 때, 버그를 알려주고 싶을 때 Issue로 편하게 남겨 주세요.

- [버그 제보](https://github.com/blackjaxx/PDFConverter/issues/new?template=bug-report.md)
- [기능 요청](https://github.com/blackjaxx/PDFConverter/issues/new?template=feature-request.md)

## 라이선스

이 프로젝트는 [MIT License](LICENSE)로 배포되며 학습, 연구, 2차 개발 목적으로 사용할 수 있습니다.

함께 들어 있는 Poppler, qpdf, Ghostscript, Tesseract 같은 서드파티 도구는 각자의 오픈소스 라이선스를 따라야 합니다. LibreOffice는 DMG에 포함되지 않으며, Office 변환 엔진은 먼저 시스템에 있는 Microsoft Office나 Apple iWork를 시도하고, 둘 다 쓸 수 없을 때만 LibreOffice 설치를 안내합니다.
