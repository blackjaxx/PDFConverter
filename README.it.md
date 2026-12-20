**🌐 Lingua della documentazione**

<div>
<a href="README.md" title="简体中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">简体中文</a>
<a href="README.zh-TW.md" title="繁體中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">繁體中文</a>
<a href="README.en.md" title="English" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">English</a>
<a href="README.ja.md" title="日本語" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">日本語</a>
<a href="README.ko.md" title="한국어" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">한국어</a>
<a href="README.ru.md" title="Русский" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Русский</a>
<a href="README.fr.md" title="Français" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Français</a>
<a href="README.es.md" title="Español" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Español</a>
<a href="README.de.md" title="Deutsch" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Deutsch</a>
<a href="README.pt-BR.md" title="Português" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Português</a>
<span title="Italiano" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #0071e3; border-radius:12px; font-size:12px; font-weight:700; line-height:18px; color:#ffffff; background-color:#0071e3;">Italiano</span>
</div>

# PDF Converter

> [!WARNING]
> **⚠️ Usi v0.6.0 o versioni precedenti? Aggiorna subito a v0.6.1**
>
> Il DMG di v0.5.2 ha un difetto di packaging: gli strumenti CLI inclusi non
> si avviano a causa di un percorso errato delle librerie dinamiche, il che
> rompe **PDF→immagine, PDF→testo, OCR e compressione** (funzionano solo
> unione, divisione e cifratura). v0.6.0 risolve il problema.
>
> [⬇️ Scarica v0.6.1](https://github.com/blackjaxx/PDFConverter/releases/latest)

**Convertitore PDF dual-form: app desktop nativo per macOS + versione web, 27 tipi di conversione (28 nella versione web), utilizzabile offline.**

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
xattr -cr /Applications/PDFConverter.app   # Rimuovi il flag di quarantena dall'app non firmata
```

**Versione web (qualsiasi sistema, un solo comando)**:

```bash
cd web && docker compose up -d --build
# apri http://localhost:8000 nel browser
```

L'immagine Docker include già Poppler / qpdf / Ghostscript / Tesseract / LibreOffice, pronta all'uso. Pagina del progetto: <https://blackjaxx.github.io/PDFConverter/>

<details>
<summary><b>💡 Dimensione dell'immagine: completa o slim</b></summary>

L'immagine completa include LibreOffice e Chromium, coprendo la conversione da suite Office e HTML → PDF. Se tratti solo PDF, usa l'immagine slim:

```bash
cd web && PDFCONV_DOCKERFILE=Dockerfile.slim docker compose up -d --build
```

| Immagine | Dimensione | Copertura |
|---|---|---|
| `web/Dockerfile` | 972 MB | Tutti i 27 tipi di conversione |
| `web/Dockerfile.slim` | 323 MB | Senza conversione Office né HTML → PDF |

Risparmi **649 MB** (la dimensione è misurata dalla CI, non stimata). L'immagine slim non richiede alcuna configurazione: i tipi il cui tool manca sono già nascosti nell'interfaccia.

</details>

### API della versione Web

FastAPI include la documentazione interattiva — disponibile appena il container è avviato:

| Endpoint | Contenuto |
|---|---|
| `http://localhost:8000/docs` | Swagger UI — ogni endpoint è direttamente invocabile |
| `http://localhost:8000/redoc` | ReDoc (più comodo da leggere) |
| `http://localhost:8000/openapi.json` | Specifica OpenAPI (leggibile dalle macchine, per altri strumenti) |

```bash
# Esporta la specifica e guarda quali endpoint ci sono
curl -s http://localhost:8000/openapi.json | python3 -c "import json,sys; print(*json.load(sys.stdin)['paths'], sep='\n')"

# Crea un job di conversione (form multipart)
curl -X POST http://localhost:8000/api/jobs \
  -F "files=@input.pdf" \
  -F "type=pdfToPNG" \
  -F 'params={"dpi": "150"}'

# Consulta lo stato del job e i risultati
curl http://localhost:8000/api/jobs -H "X-Access-Token: <token>"
```

> ⚠️ **Per le installazioni pubbliche imposta sempre `PDFCONV_ACCESS_TOKEN`** — altrimenti chiunque può chiamare il tuo servizio e consumare il tuo disco.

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
| AI | Riassunto / traduzione / Markdown | DeepSeek Chat API |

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
| **Chiave API DeepSeek** | Riassunto / traduzione / Markdown con AI | Da inserire in "Impostazioni → DeepSeek" |

> 💡 **La conversione dei documenti Office usa una degradazione intelligente**: prima Microsoft Office → poi Apple iWork → infine LibreOffice. La stragrande maggioranza degli utenti non deve installare LibreOffice.

## Prestazioni

I concorrenti pubblicano numeri (Stirling-PDF mette in evidenza il consumo di memoria); questo progetto non aveva alcun benchmark, quindi a «quanti secondi per pagina» e «quanta memoria» non c'era risposta. Ora c'è un benchmark riproducibile:

```bash
Scripts/bench.sh          # esecuzione completa (10 pagine + 100 pagine)
```

| Benchmark | 10 pagine | 100 pagine | Picco di memoria (10 / 100 pagine) | Strumento |
|---|---|---|---|---|
| PDF → PNG | 2.38s | 22.62s | 69 / 80 MB | `pdftoppm` |
| Compressione (preset ebook) | 0.28s | 2.05s | 34 / 77 MB | `gs` |
| Linearizzazione | 0.03s | 0.04s | 5 / 6 MB | `qpdf` |
| OCR PDF ricercabile | 15.30s | non misurato¹ | 128 MB | `pdftoppm` + `tesseract` |

> Ambiente: runner macOS di GitHub Actions (macOS 24.6 / arm64 / 3 core). Il tempo cresce **quasi linearmente** con il numero di pagine (×10 pagine → ×9.5 tempo).
> **L'OCR è il collo di bottiglia netto**: dei 15.30s la rasterizzazione ne prende solo 2.26s, Tesseract pagina per pagina 13.04s.
> ¹ L'OCR viene misurato solo sul campione da 10 pagine: 100 pagine richiedono oltre due minuti, troppi per ogni run di CI.
> «rapporto di compressione del 100%» non è un bug: il campione è una scansione (un JPEG per pagina), quindi Ghostscript non ha più nulla da stringere, si limita a impacchettare. Ogni run di CI ripete la misurazione e salva la tabella come artifact, così si può seguire l'andamento.

## Lingua dell'interfaccia

Dopo aver modificato o aggiunto una traduzione, verifica la coerenza delle chiavi e dei segnaposto in tutti gli 11 file di lingua:

```bash
python3 Scripts/verify_strings.py
```

La landing page (`lang/*.js` — 11 pacchetti linguistici × 111 voci) è una risorsa separata e ha il proprio verificatore. Controlla l'insieme e l'ordine delle chiavi, le chiavi duplicate, i valori vuoti, la coerenza tra URL e segnaposto, oltre alla terminologia `AI` (le grafie isolate `KI` / `IA` vengono rifiutate):

```bash
python3 Scripts/verify_lang_js.py
```

La versione web (`web/static/lang/*.js` — 11 pacchetti linguistici × 139 voci) viene verificata da un altro script:

```bash
python3 Scripts/verify_web_lang.py
```

Verifica in una sola volta tutti e tre i set di risorse (app desktop / landing page / versione web) e il layout dei prodotti Xcode:

```bash
Scripts/verify_all.sh
```

Tutti questi script terminano con il codice di uscita `0` in caso di successo; la base terminologica condivisa è in [docs/TERMINOLOGY.md](docs/TERMINOLOGY.md).

L'app desktop supporta **11 lingue dell'interfaccia**. Cambiala in qualsiasi momento in *Impostazioni → Lingua dell'interfaccia* — l'interfaccia si aggiorna all'istante, senza riavvio.

简体中文 · 繁體中文 · English · 日本語 · 한국어 · Русский · Français · Español · Deutsch · Português · Italiano

La scelta viene salvata localmente e ripristinata al successivo avvio. Senza una scelta esplicita, l'app segue la lingua di sistema (cinese semplificato e tradizionale vengono distinti automaticamente). Tutti i testi si trovano in `PDFConverter/Resources/*.lproj/Localizable.strings` — 125 voci per lingua. Le PR che aggiungono o correggono traduzioni sono benvenute.

## Requisiti di sistema

| Voce | Versione minima | Versione consigliata |
|------|---------|-----------|
| Sistema operativo | macOS 13.0 Ventura | macOS 14 Sonoma o successivo |
| Architettura | Apple Silicon (M1/M2/M3/M4) | Come sopra |
| Memoria | 2 GB di RAM | 4 GB+ |
| Spazio su disco | 500 MB | 1 GB (inclusi i pacchetti linguistici per l'OCR) |
| Rete | Necessaria solo per le funzioni AI (API DeepSeek) | — |

> ⚠️ **La Release attuale supporta solo Apple Silicon (arm64)**. Gli utenti Mac con Intel devono compilare localmente (vedi "Compilazione dal codice sorgente" qui sotto).

## Privacy e permessi

| Funzionalità | Richiede rete |
|------|------------|
| PDF / immagini / testo / OCR / Office / operazioni sulle pagine / compressione / cifratura | ❌ Completamente offline |
| Riassunto / traduzione / Markdown con AI | ✅ Richiede connessione (chiama l'API DeepSeek) |

L'app **non accede spontaneamente a internet** (fatta eccezione per le funzioni AI) e non prevede alcuna telemetria o raccolta di dati. Le funzioni AI **non caricano il PDF originale**, ma inviano soltanto il testo estratto.

| Permesso | Finalità |
|------|------|
| **Lettura/scrittura dei file** (autorizzazione dell'utente) | Selezionare il PDF / l'immagine di input e la cartella di output |
| **Accesso alla rete in uscita** | Solo le funzioni AI contattano l'API DeepSeek |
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

**D: Le funzioni AI non funzionano?**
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
# 1. Installa le dipendenze di sviluppo (necessario per eseguire dai sorgenti)
brew install poppler qpdf ghostscript tesseract
# (opzionale) la conversione Office richiede LibreOffice, ma OfficeAutomationEngine
# proverà prima un'installazione esistente di Microsoft Office o Apple iWork
brew install --cask libreoffice

# 2. Apri il progetto
open PDFConverter.xcodeproj
# Xcode → Product → Run (Cmd+R)

# 3. Esegui i test unitari del pacchetto Core
cd Packages/PDFConverterCore && swift test

# 4. Crea il DMG (in locale)
./Scripts/bundle-tools.sh && ./Scripts/package-dmg.sh
```

## Architettura del progetto

Questo è un progetto open source pensato per **lo studio e lo sviluppo ulteriore**, dal design chiaro e dai commenti dettagliati, adatto a chi è alle prime armi con Swift / SwiftUI e vuole capire l'architettura completa di un'app macOS.

```
**Architettura a livelli**: un livello app SwiftUI (`PDFConverter`) sopra un core Swift Package (`PDFConverterCore`), che gestisce gli strumenti CLI e il framework PDFKit di sistema. Il diagramma completo è in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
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
| 8 | `PDFConverter/Services/AI/AppLLMEngine.swift` | Comprendere il flusso di integrazione AI (estrazione del testo → API → output) |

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
