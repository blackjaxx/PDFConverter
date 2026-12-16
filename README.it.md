<div align="right">
<details>
<summary><b>Lingua</b></summary>

- [English](README.en.md)
- [简体中文](README.md)
- [繁體中文](README.zh-TW.md)
- [日本語](README.ja.md)
- [한국어](README.ko.md)
- [Русский](README.ru.md)
- [Français](README.fr.md)
- [Español](README.es.md)
- [Deutsch](README.de.md)
- [Português](README.pt-BR.md)
- **Italiano**

</details>
</div>

# PDF Converter

**Convertitore PDF dual-form: app desktop nativo per macOS + versione web, 23 tipi di conversione, utilizzabile offline.**

Trascina un PDF ed esporta immagini, testo, Word, Excel, PDF ricercabile, Markdown — la versione desktop non richiede alcuna connessione.

![Icona dell'app](docs/app-icon-preview.png)

![Interfaccia della versione web](docs/web-ui.png)

[![macOS](https://img.shields.io/badge/macOS-13%2B-0071e3?style=flat)](https://www.apple.com/macos/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/blackjaxx/PDFConverter?style=flat)](https://github.com/blackjaxx/PDFConverter/stargazers)
[![Release](https://img.shields.io/github/v/release/blackjaxx/PDFConverter?label=Release&color=blue)](https://github.com/blackjaxx/PDFConverter/releases)

## Avvio rapido

**Versione desktop (macOS 13+)**: scarica il `.dmg` dalla pagina [Releases](https://github.com/blackjaxx/PDFConverter/releases), trascinalo in `Applications`, quindi:

```bash
xattr -cr /Applications/PDFConverter.app   # 清除未签名应用的隔离标记
```

**Versione web (qualsiasi sistema, un solo comando)**:

```bash
cd web && docker compose up -d --build
# 浏览器打开 http://localhost:8000
```

L'immagine Docker include già Poppler / qpdf / Ghostscript / Tesseract / LibreOffice, pronta all'uso. Puoi anche visitare la [demo online](https://blackjaxx.github.io/PDFConverter/).

## Due forme

|  | Versione desktop (SwiftUI) | Versione web (FastAPI + Docker) |
|---|---|---|
| Esecuzione | Sul proprio computer | Server / NAS / host cloud |
| Interfaccia | App nativa macOS | Browser (anche da cellulare) |
| Installazione | Download del DMG | `docker compose up` |
| Offline | ✅ Completamente offline | Richiede il server online |
| Adatto a | Uso quotidiano personale | Team / condivisione tra più persone |

La versione web è il porting dell'architettura B/S: i motori di conversione corrispondono uno a uno a quelli della versione desktop; PDFKit e WebKit, esclusivi di macOS, sono sostituiti rispettivamente da PyMuPDF e Chromium (Playwright). La versione web è anche una PWA e può essere installata sulla schermata Home del cellulare.

La versione web offre inoltre: coda di attività (limite di concorrenza, avanzamento in tempo reale via SSE, nuovo tentativo in caso di errore), pannello dei parametri per tipo (DPI / intervallo di pagine / livello di compressione / dimensione del filigrana / preset della lingua OCR), comandi di installazione copiabili quando manca uno strumento e autenticazione tramite token di accesso.

![Cassetta degli attrezzi](docs/web-toolbox.png)

### Variabili d'ambiente comuni della versione web

| Variabile | Predefinito | Descrizione |
|------|------|------|
| `DEEPSEEK_API_KEY` | vuota | Chiave lato server per le funzioni AI (se non impostata, viene inserita localmente dal frontend) |
| `PDFCONV_ACCESS_TOKEN` | vuota | Se impostata, tutte le API richiedono il token (consigliata per le distribuzioni su internet pubblico) |
| `PDFCONV_UPLOAD_LIMIT_MB` | 100 | Limite massimo di dimensione per un singolo upload |
| `PDFCONV_MAX_CONCURRENT` | 2 | Numero di conversioni eseguite contemporaneamente |

L'elenco completo delle API e le raccomandazioni di sicurezza si trovano in **[web/README.md](web/README.md)**.

## Matrice delle funzionalità

| Categoria | Tipi supportati | Motore utilizzato |
|------|-----------|-----------|
| PDF → immagine | PNG / JPEG / TIFF | Poppler (pdftoppm) |
| Immagine → PDF | PNG / JPEG → PDF | PDFKit (nativo di sistema) |
| PDF → testo | Estrazione di testo semplice | Poppler (pdftotext) |
| Office → PDF | Word / Excel / PPT | Degradazione intelligente: Microsoft Office → Apple iWork → LibreOffice |
| PDF → Office | Word / Excel | Degradazione intelligente: Microsoft Office → Apple iWork → LibreOffice |
| HTML → PDF | Pagina web → PDF | WebKit (WKWebView) |
| Operazioni sulle pagine | Unisci / dividi / ruota | PDFKit + qpdf |
| Ottimizzazione | Compressione dei PDF | Ghostscript |
| Modifica | Aggiunta del filigrana | PDFKit |
| Sicurezza | Cifratura / decifratura | qpdf (AES a 256 bit) |
| OCR | PDF ricercabile | Tesseract |
| IA | Riassunto / traduzione / Markdown | DeepSeek Chat API |

> 💡 In caso di errore, ogni funzionalità mostra un messaggio chiaro + i dettagli completi dello stderr. Impostazioni → Mostra log consente di consultare gli ultimi 500 log direttamente nell'app.

> 🌐 **Differenze nei motori della versione web**: le funzionalità sono le stesse della tabella precedente; tra esse, Immagine→PDF / Unisci / Ruota / Filigrana sono implementati da PyMuPDF
> (in sostituzione del PDFKit esclusivo di macOS), la conversione tra i formati Office passa uniformemente da LibreOffice headless (nessun AppleScript sul server),
> mentre HTML→PDF usa Chromium (Playwright).

## Strumenti integrati (pronti all'uso)

L'App Bundle e l'immagine Docker includono già i seguenti strumenti CLI, **senza alcuna installazione aggiuntiva**:

| Strumento | Origine | Utilizzo |
|------|------|------|
| `pdftoppm` / `pdftotext` | Poppler | PDF → immagine / testo |
| `qpdf` | Qpdf | Divisione / cifratura / decifratura dei PDF |
| `gs` | Ghostscript | Compressione dei PDF |
| `tesseract` | Tesseract OCR | PDF da immagine → PDF ricercabile |
| `tessdata/*` | Pacchetti linguistici di Tesseract | chi_sim / eng ecc. |

Le funzionalità seguenti **servono solo quando l'utente le utilizza**: l'app le rileva automaticamente e suggerisce l'installazione:

| Dipendenza | Quando è necessaria | Come installarla |
|------|---------|-----------|
| **Microsoft Office 365** | Conversione Office → PDF | Utilizzata automaticamente se già acquistata |
| **Apple iWork** (Pages/Numbers/Keynote) | Conversione Office → PDF | Già presente nel sistema o download gratuito dall'App Store |
| **LibreOffice** | Quando nessuno dei due precedenti è installato | `brew install --cask libreoffice` |
| **Chiave API DeepSeek** | Riassunto / traduzione / Markdown con IA | Da inserire in "Impostazioni → DeepSeek" |

> 💡 **La conversione dei documenti Office usa una degradazione intelligente**: prima Microsoft Office → poi Apple iWork → infine LibreOffice. La stragrande maggioranza degli utenti non deve installare LibreOffice.

## Requisiti di sistema

| Voce | Versione minima | Versione consigliata |
|------|---------|-----------|
| Sistema operativo | macOS 13.0 Ventura | macOS 14 Sonoma o successivo |
| Architettura | Apple Silicon (M1/M2/M3/M4) | Come sopra |
| Memoria | 2 GB di RAM | 4 GB+ |
| Spazio su disco | 500 MB | 1 GB (inclusi i pacchetti linguistici per l'OCR) |
| Rete | Necessaria solo per le funzioni IA (API DeepSeek) | — |

> ⚠️ **La Release attuale supporta solo Apple Silicon (arm64)**. Gli utenti Mac con Intel devono compilare localmente (vedi "Compilazione dal codice sorgente" qui sotto).

## Privacy e permessi

| Funzionalità | Richiede rete |
|------|------------|
| PDF / immagini / testo / OCR / Office / operazioni sulle pagine / compressione / cifratura | ❌ Completamente offline |
| Riassunto / traduzione / Markdown con IA | ✅ Richiede connessione (chiama l'API DeepSeek) |

L'app **non accede spontaneamente a internet** (fatta eccezione per le funzioni IA) e non prevede alcuna telemetria o raccolta di dati. Le funzioni IA **non caricano il PDF originale**, ma inviano soltanto il testo estratto.

| Permesso | Finalità |
|------|------|
| **Lettura/scrittura dei file** (autorizzazione dell'utente) | Selezionare il PDF / l'immagine di input e la cartella di output |
| **Accesso alla rete in uscita** | Solo le funzioni IA contattano l'API DeepSeek |
| **Accesso al Keychain** | Conservazione della chiave API DeepSeek |
| **Esecuzione degli strumenti helper** | Invocazione delle CLI incluse nel Bundle (pdftoppm / qpdf ecc.) |

L'app **non utilizza la sandbox** (la sandbox è disattivata per consentire l'esecuzione degli strumenti CLI inclusi). Se hai preoccupazioni di sicurezza, è consigliabile scaricare il DMG soltanto dalla Release ufficiale ed evitare versioni di provenienza ignota.

## Domande frequenti

**D: All'apertura dopo il download compare "non è possibile verificare lo sviluppatore"?**
R: Perché l'app non è firmata da Apple. Esegui il comando `xattr -cr` qui sopra per rimuovere il contrassegno di quarantena.

**D: La conversione dei documenti Office restituisce l'errore "LibreOffice non trovato"?**
R: Significa che sul sistema non è installato nessuno tra Microsoft Office, iWork e LibreOffice. Basta installarne uno.

**D: Il risultato della conversione OCR mostra caratteri illeggibili?**
R: Controlla il parametro della lingua OCR nelle impostazioni. Usa `chi_sim` per il cinese semplificato, `chi_tra` per il tradizionale, `eng` per l'inglese e collega più lingue con `+` (ad esempio `chi_sim+eng`).

**D: Le funzioni IA non funzionano?**
R: È necessario configurare la chiave API in "Impostazioni → DeepSeek". Indirizzo per richiedere la chiave: https://platform.deepseek.com/api_keys

**D: L'app non si avvia o si chiude inaspettatamente?**
R: Apri "Impostazioni → Log di debug → Mostra log" per consultare gli errori recenti oppure filtra per subsystem `com.local.pdfconverter` in Console.app su macOS.

## Compilazione dal codice sorgente

> ⚠️ **Prima di eseguire dal codice sorgente è necessario installare gli strumenti CLI**. `Resources/tools/` nel repository contiene soltanto un file README
> segnaposto — i binari reali degli strumenti vengono inseriti nell'app da `Scripts/bundle-tools.sh` quando la CI pubblica il DMG.
> Se cloni ed esegui direttamente, nell'app non ci sono strumenti inclusi; e, se anche il computer non li ha installati tramite Homebrew,
> all'avvio comparirà l'avviso "alcuni strumenti non sono installati" e le funzioni PDF → immagine / testo, compressione, cifratura, OCR ecc. riporteranno
> l'errore "strumento locale non trovato". Questo è il comportamento previsto, non è un bug.

```bash
# 1. 安装开发依赖（从源码运行时必需）
brew install poppler qpdf ghostscript tesseract
# （可选）Office 文档转换需要 LibreOffice，但 OfficeAutomationEngine
# 会优先尝试系统已有的 Microsoft Office 或 Apple iWork
brew install --cask libreoffice

# 2. 打开项目
open PDFConverter.xcodeproj
# Xcode → Product → Run (Cmd+R)

# 3. 运行 Core 包单元测试
cd Packages/PDFConverterCore && swift test

# 4. 打包 DMG（本地）
./Scripts/bundle-tools.sh && ./Scripts/package-dmg.sh
```

## Architettura del progetto

Questo è un progetto open source pensato per **lo studio e lo sviluppo ulteriore**, dal design chiaro e dai commenti dettagliati, adatto a chi è alle prime armi con Swift / SwiftUI e vuole capire l'architettura completa di un'app macOS.

```
┌──────────────────────────────────────────────────┐
│   PDFConverter（SwiftUI App 层）                   │
│   ├── App/PDFConverterApp.swift    → 应用入口       │
│   ├── Views/                      → UI 视图        │
│   ├── ViewModels/AppViewModel.swift → 核心 ViewModel │
│   ├── Services/AppWebKitEngine.swift → HTML→PDF    │
│   └── Services/AI/                → DeepSeek 集成   │
└────────────────────┬─────────────────────────────┘
                     │ import PDFConverterCore
┌────────────────────▼─────────────────────────────┐
│   PDFConverterCore（Swift Package 核心层）          │
│   ├── Protocols/ConversionEngine.swift → 引擎协议  │
│   ├── Models/      → 数据模型（类型/任务/参数）      │
│   ├── Services/    → 注册表/编排器/工具定位/进程执行  │
│   └── Engines/     → 各 CLI 引擎实现               │
└────────────────────┬─────────────────────────────┘
                     │ Process / PDFKit
┌────────────────────▼─────────────────────────────┐
│   系统工具层                                       │
│   PDFKit（macOS 原生）+ CLI 工具（Poppler 等）       │
└──────────────────────────────────────────────────┘
```

**L'astrazione centrale è il motore pluggable**: per aggiungere un nuovo tipo di conversione basta implementare un `ConversionEngine` e registrarlo nell'`EngineRegistry`, senza modificare il codice esistente.

### Guida alla navigazione del codice (per principianti)

| Passo | File | Obiettivo di apprendimento |
|------|------|---------|
| 1 | `Packages/PDFConverterCore/.../ConversionType.swift` | Comprendere la progettazione delle enumerazioni per tipi e categorie di conversione |
| 2 | `Packages/PDFConverterCore/.../ConversionEngine.swift` | Comprendere il protocollo principale: Context, Result, Error |
| 3 | `Packages/PDFConverterCore/.../EngineRegistry.swift` | Comprendere l'iniezione delle dipendenze e la registrazione dei motori |
| 4 | `Packages/PDFConverterCore/.../JobOrchestrator.swift` | Comprendere il pattern di schedulazione dei task con Actor |
| 5 | Scegli un Engine (ad esempio `PDFKitEngine.swift`) | Comprendere l'implementazione concreta di un motore |
| 6 | `PDFConverter/ViewModels/AppViewModel.swift` | Comprendere il pattern MVVM e la gestione dello stato della UI |
| 7 | `PDFConverter/Views/ContentView.swift` | Comprendere il layout di navigazione di SwiftUI |
| 8 | `PDFConverter/Services/AI/AppLLMEngine.swift` | Comprendere il flusso di integrazione IA (estrazione del testo → API → output) |

Tutto il codice sorgente contiene commenti dettagliati in cinese. Il diagramma completo del flusso di dati, la spiegazione dei percorsi chiave e le 6 idee di design fondamentali si trovano in **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**.

### Distribuzione

È sufficiente inviare un tag Git nel formato `v*` per attivare la compilazione automatica e il caricamento del DMG tramite GitHub Actions:

```bash
git tag v0.6.0
git push origin v0.6.0
```

Flusso di compilazione: installazione delle dipendenze Homebrew → pacchettizzazione degli strumenti CLI → `xcodebuild build` → estrazione del `.app` → generazione del `.dmg` → caricamento nella Release. Il workflow è definito in [.github/workflows/release.yml](.github/workflows/release.yml).

## Documentazione

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — architettura completa, flusso di dati e idee di design
- [web/README.md](web/README.md) — elenco completo delle API della versione web e raccomandazioni di sicurezza
- [CHANGELOG.md](CHANGELOG.md) — registro delle modifiche per versione

## Feedback

In caso di conversioni fallite, nuove funzionalità da proporre o bug da segnalare, apri una Issue:

- [Segnalazione di bug](https://github.com/blackjaxx/PDFConverter/issues/new?template=bug-report.md)
- [Proposta di funzionalità](https://github.com/blackjaxx/PDFConverter/issues/new?template=feature-request.md)

## Licenza

Questo progetto è distribuito con la [MIT License](LICENSE), per studio, ricerca e sviluppo ulteriore.

Per gli strumenti di terze parti inclusi, come Poppler, qpdf, Ghostscript, Tesseract ecc., valgono le rispettive licenze open source. LibreOffice non è incluso nel DMG; il motore di conversione Office tenta prima Microsoft Office o Apple iWork già presenti sul sistema e suggerisce l'installazione di LibreOffice solo quando nessuno dei due è disponibile.
