**🌐 Dokumentationssprache**

<div>
<a href="README.md" title="简体中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">简体中文</a>
<a href="README.zh-TW.md" title="繁體中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">繁體中文</a>
<a href="README.en.md" title="English" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">English</a>
<a href="README.ja.md" title="日本語" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">日本語</a>
<a href="README.ko.md" title="한국어" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">한국어</a>
<a href="README.ru.md" title="Русский" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Русский</a>
<a href="README.fr.md" title="Français" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Français</a>
<a href="README.es.md" title="Español" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Español</a>
<span title="Deutsch" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #0071e3; border-radius:12px; font-size:12px; font-weight:700; line-height:18px; color:#ffffff; background-color:#0071e3;">Deutsch</span>
<a href="README.pt-BR.md" title="Português" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Português</a>
<a href="README.it.md" title="Italiano" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Italiano</a>
</div>

# PDF Converter

> [!WARNING]
> **⚠️ Du nutzt v0.6.0 oder älter? Aktualisiere sofort auf v0.6.1**
>
> Das v0.5.2-DMG hat einen Packaging-Fehler: Die mitgelieferten CLI-Werkzeuge
> starten wegen eines falschen Pfads für dynamische Bibliotheken nicht, wodurch
> **PDF→Bild, PDF→Text, OCR und Komprimierung vollständig ausfallen**
> (nur Zusammenführen, Teilen und Verschlüsseln funktionieren).
> v0.6.0 behebt das.
>
> [⬇️ v0.6.1 herunterladen](https://github.com/blackjaxx/PDFConverter/releases/latest)

**Dual-Form-PDF-Konverter: native macOS-Desktop-App + Web-Version, 27 Konvertierungstypen (28 in der Web-Version), vollständig offline nutzbar.**

Ziehen Sie ein PDF hinein und exportieren Sie Bilder, Text, Word, Excel, durchsuchbare PDFs, Markdown — die Desktop-App greift nie auf das Netzwerk zu.

![App-Symbol](docs/app-icon-preview.png)

![Oberfläche der Web-Version](docs/web-ui.png)

[![macOS](https://img.shields.io/badge/macOS-13%2B-0071e3?style=flat)](https://www.apple.com/macos/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/blackjaxx/PDFConverter?style=flat)](https://github.com/blackjaxx/PDFConverter/stargazers)
[![Release](https://img.shields.io/github/v/release/blackjaxx/PDFConverter?label=Release&color=blue)](https://github.com/blackjaxx/PDFConverter/releases)

## Schnellstart

**Desktop-App (macOS 13+)**: Laden Sie die `.dmg` von [Releases](https://github.com/blackjaxx/PDFConverter/releases) herunter, ziehen Sie sie in `Applications`, und führen Sie dann aus:

```bash
xattr -cr /Applications/PDFConverter.app   # Quarantäne-Flag der nicht signierten App entfernen
```

**Web-Version (beliebige Systeme, ein einziger Befehl)**:

```bash
cd web && docker compose up -d --build
# http://localhost:8000 im Browser öffnen
```

Das Docker-Image bringt Poppler / qpdf / Ghostscript / Tesseract / LibreOffice bereits mit und ist sofort einsatzbereit. Projektseite: <https://blackjaxx.github.io/PDFConverter/>

<details>
<summary><b>💡 Bildgröße: full vs. slim</b></summary>

Das volle Image enthält LibreOffice und Chromium und deckt damit Office-Konvertierung und HTML → PDF ab. Wenn du nur PDFs verarbeitest, nimm das slim Image:

```bash
cd web && PDFCONV_DOCKERFILE=Dockerfile.slim docker compose up -d --build
```

| Image | Größe | Abdeckung |
|---|---|---|
| `web/Dockerfile` | 972 MB | Alle 27 Konvertierungstypen |
| `web/Dockerfile.slim` | 323 MB | Ohne Office-Konvertierung und HTML → PDF |

Spart **649 MB** (die Größe misst die CI, sie ist nicht geschätzt). Das slim Image braucht keine Zusatzkonfiguration: Typen, deren Werkzeug fehlt, werden in der Oberfläche ohnehin ausgeblendet.

</details>

### API der Web-Version

FastAPI bringt interaktive Dokumentation mit — sobald der Container läuft, ist sie da:

| Endpunkt | Inhalt |
|---|---|
| `http://localhost:8000/docs` | Swagger UI — jeder Endpunkt direkt aufrufbar |
| `http://localhost:8000/redoc` | ReDoc (besser zum Lesen) |
| `http://localhost:8000/openapi.json` | OpenAPI-Spezifikation (maschinenlesbar, für andere Werkzeuge) |

```bash
# Spezifikation exportieren und Endpunkte ansehen
curl -s http://localhost:8000/openapi.json | python3 -c "import json,sys; print(*json.load(sys.stdin)['paths'], sep='\n')"

# Konvertierungsjob anlegen (Multipart-Formular)
curl -X POST http://localhost:8000/api/jobs \
  -F "files=@input.pdf" \
  -F "type=pdfToPNG" \
  -F 'params={"dpi": "150"}'

# Jobstatus und Ergebnisse abfragen
curl http://localhost:8000/api/jobs -H "X-Access-Token: <token>"
```

> ⚠️ **Bei öffentlichen Deployments immer `PDFCONV_ACCESS_TOKEN` setzen** — sonst kann jeder deinen Konvertierungsdienst aufrufen und deine Platte füllen.

## Die beiden Formen

|  | Desktop-App (SwiftUI) | Web-Version (FastAPI + Docker) |
|---|---|---|
| Ausführung | Auf dem lokalen Rechner | Server / NAS / Cloud-Host |
| Oberfläche | Native macOS-App | Browser (auch mobil) |
| Installation | DMG herunterladen | `docker compose up` |
| Offline | ✅ Vollständig offline | Erfordert einen erreichbaren Server |
| Geeignet für | Persönlichen täglichen Gebrauch | Teams / gemeinsame Nutzung durch mehrere Personen |

Die Web-Version ist eine B/S-Portierung: Ihre Konvertierungs-Engines entsprechen eins zu eins denen der Desktop-App; das nur unter macOS verfügbare PDFKit und WebKit werden durch PyMuPDF beziehungsweise Chromium (Playwright) ersetzt. Die Web-Version ist zugleich eine PWA und lässt sich auf dem Startbildschirm eines Smartphones installieren.

Die Web-Version bietet zusätzlich: eine Aufgabenwarteschlange (Grenze der Parallelität, Fortschritt in Echtzeit per SSE, Wiederholung nach Fehlern), Parameterfelder je Typ (DPI / Seitenbereich / Kompressionsstufe / Schriftgröße des Wasserzeichens / OCR-Sprachvoreinstellungen), kopierfertige Installationsbefehle, wenn ein Werkzeug fehlt, sowie eine Authentifizierung über Zugriffstoken.

![Werkzeugkasten](docs/web-toolbox.png)

### Häufige Umgebungsvariablen der Web-Version

| Variable | Standard | Beschreibung |
|------|------|------|
| `DEEPSEEK_API_KEY` | Leer | Serverseitiger Schlüssel für die AI-Funktionen (ohne ihn wird er lokal im Frontend eingetragen) |
| `PDFCONV_ACCESS_TOKEN` | Leer | Wenn gesetzt, muss jede API-Anfrage das Token mitführen (für öffentliche Deployments empfohlen) |
| `PDFCONV_UPLOAD_LIMIT_MB` | 100 | Maximale Upload-Größe pro Vorgang |
| `PDFCONV_MAX_CONCURRENT` | 2 | Anzahl der gleichzeitig ausgeführten Konvertierungsaufgaben |

Die vollständige API-Übersicht und Empfehlungen zur Härtung finden Sie in **[web/README.md](web/README.md)**.

## Funktionsmatrix

| Kategorie | Unterstützte Typen | Verwendete Engine |
|------|-----------|-----------|
| PDF → Bilder | PNG / JPEG / TIFF | Poppler (pdftoppm) |
| Bilder → PDF | PNG / JPEG → PDF | PDFKit (nativ im System) |
| PDF → Text | Einfache Textextraktion | Poppler (pdftotext) |
| Office → PDF | Word / Excel / PPT | Intelligenter Fallback: Microsoft Office → Apple iWork → LibreOffice |
| PDF → Office | Word / Excel | Intelligenter Fallback: Microsoft Office → Apple iWork → LibreOffice |
| HTML → PDF | Webseite nach PDF | WebKit (WKWebView) |
| Seitenoperationen | Zusammenführen / Teilen / Drehen | PDFKit + qpdf |
| Optimierung | PDF-Komprimierung | Ghostscript |
| Bearbeitung | Wasserzeichen hinzufügen | PDFKit |
| Sicherheit | Verschlüsseln / Entschlüsseln | qpdf (256-Bit-AES) |
| OCR | Durchsuchbares PDF | Tesseract |
| AI | Zusammenfassung / Übersetzung / Markdown | DeepSeek Chat API |

> 💡 Bei jedem Fehler gibt es eine klare Fehlermeldung samt vollständiger stderr-Details. Einstellungen → Protokolle anzeigen zeigt die letzten 500 Protokollzeilen in der App an.

> 🌐 **Engine-Unterschiede in der Web-Version**: Der Funktionsumfang entspricht der obigen Tabelle; Bilder→PDF / Zusammenführen / Drehen / Wasserzeichen werden von PyMuPDF umgesetzt
> (als Ersatz für das nur unter macOS verfügbare PDFKit), Office-Umwandlungen laufen einheitlich über LibreOffice headless (serverseitig ohne AppleScript),
> und HTML→PDF nutzt Chromium (Playwright).

## Mitgelieferte Werkzeuge (sofort einsatzbereit)

Das App-Bundle und das Docker-Image bündeln die folgenden CLI-Werkzeuge, **ohne zusätzliche Installation**:

| Werkzeug | Quelle | Verwendungszweck |
|------|------|------|
| `pdftoppm` / `pdftotext` | Poppler | PDF → Bilder / Text |
| `qpdf` | Qpdf | PDF teilen / verschlüsseln / entschlüsseln |
| `gs` | Ghostscript | PDF-Komprimierung |
| `tesseract` | Tesseract OCR | Bild-PDF → durchsuchbares PDF |
| `tessdata/*` | Tesseract-Sprachpakete | chi_sim / eng usw. |

Die folgenden Funktionen werden **erst dann benötigt, wenn Sie sie tatsächlich verwenden**; die App erkennt sie automatisch und bietet die Installation an:

| Abhängigkeit | Wann nötig | Installation |
|------|---------|-----------|
| **Microsoft Office 365** | Office → PDF-Konvertierung | Wird automatisch genutzt, wenn bereits vorhanden |
| **Apple iWork** (Pages/Numbers/Keynote) | Office → PDF-Konvertierung | Im System enthalten oder kostenlos im App Store erhältlich |
| **LibreOffice** | Wenn keine der beiden obigen installiert ist | `brew install --cask libreoffice` |
| **DeepSeek API Key** | AI-Zusammenfassung / Übersetzung / Markdown | Unter „Einstellungen → DeepSeek“ eintragen |

> 💡 **Die Konvertierung von Office-Dokumenten nutzt einen intelligenten Fallback**: Zuerst wird Microsoft Office aufgerufen, dann Apple iWork, zuletzt LibreOffice. Die allermeisten Benutzer müssen LibreOffice nicht installieren.

## Performance

Die Wettbewerber veröffentlichen Zahlen (Stirling-PDF betont den Speicherverbrauch); dieses Projekt hatte gar keinen Benchmark, auf „wie viele Sekunden pro Seite“ oder „wie viel Speicher“ gab es keine Antwort. Jetzt gibt es einen reproduzierbaren Benchmark:

```bash
Scripts/bench.sh          # kompletter Lauf (10 Seiten + 100 Seiten)
```

| Benchmark | 10 Seiten | 100 Seiten | Spitzenbelegung (10 / 100 Seiten) | Werkzeug |
|---|---|---|---|---|
| PDF → PNG | 2.38s | 22.62s | 69 / 80 MB | `pdftoppm` |
| Komprimierung (Preset ebook) | 0.28s | 2.05s | 34 / 77 MB | `gs` |
| Linearisierung | 0.03s | 0.04s | 5 / 6 MB | `qpdf` |
| OCR durchsuchbares PDF | 15.30s | nicht gemessen¹ | 128 MB | `pdftoppm` + `tesseract` |

> Umgebung: GitHub-Actions-macOS-Runner (macOS 24.6 / arm64 / 3 Kerne). Die Laufzeit wächst **nahezu linear** mit der Seitenzahl (×10 Seiten → ×9.5 Zeit).
> **OCR ist der klare Engpass**: von 15.30s entfallen auf das Rasterisieren nur 2.26s, auf Tesseract je Seite 13.04s.
> ¹ OCR wird nur an der 10-Seiten-Stichprobe gemessen: 100 Seiten dauern über zwei Minuten — zu viel für jeden CI-Lauf.
> „100 % Komprimierungsrate“ ist kein Fehler: die Stichprobe ist ein Scan (ein JPEG pro Seite), Ghostscript kann also nichts mehr schrumpfen und packt nur neu. Die CI wiederholt die Messung bei jedem Lauf und legt die Tabelle als Artefakt ab — so lässt sich der Verlauf vergleichen.

## Oberflächensprache

Nach Änderungen oder Ergänzungen einer Übersetzung lassen Sie sich die Konsistenz der Schlüssel und Platzhalter in allen 11 Sprachdateien prüfen:

```bash
python3 Scripts/verify_strings.py
```

Die Landingpage (`lang/*.js` — 11 Sprachpakete × 111 Einträge) ist ein eigenständiges Asset und hat ein eigenes Prüfskript. Es prüft die Schlüsselmenge **und ihre Reihenfolge**, doppelte Schlüssel, leere Werte, die Konsistenz von URLs und Platzhaltern sowie die `AI`-Terminologie (eigenständige Schreibweisen `KI` / `IA` werden abgelehnt):

```bash
python3 Scripts/verify_lang_js.py
```

Die Web-Version (`web/static/lang/*.js` — 11 Sprachpakete × 139 Einträge) wird mit einem weiteren Skript geprüft:

```bash
python3 Scripts/verify_web_lang.py
```

Prüfen Sie alle drei Asset-Sätze (Desktop-App / Landingpage / Web-Version) und das Layout der Xcode-Produkte in einem Durchgang:

```bash
Scripts/verify_all.sh
```

Alle diese Skripte beenden sich bei Erfolg mit dem Exitcode `0`; die gemeinsame Terminologiebasis steht in [docs/TERMINOLOGY.md](docs/TERMINOLOGY.md).

Die Desktop-App unterstützt **11 Oberflächensprachen**. Wechseln Sie jederzeit unter *Einstellungen → Oberflächensprache* — die Oberfläche aktualisiert sich sofort, ohne Neustart.

简体中文 · 繁體中文 · English · 日本語 · 한국어 · Русский · Français · Español · Deutsch · Português · Italiano

Ihre Wahl wird lokal gespeichert und beim nächsten Start wiederhergestellt. Ohne ausdrückliche Wahl folgt die App der Systemsprache (vereinfachtes und traditionelles Chinesisch werden automatisch unterschieden). Alle Texte liegen in `PDFConverter/Resources/*.lproj/Localizable.strings` — 125 Einträge je Sprache. PRs zum Ergänzen oder Korrigieren von Übersetzungen sind willkommen.

## Systemvoraussetzungen

| Punkt | Mindestversion | Empfohlene Version |
|------|---------|-----------|
| Betriebssystem | macOS 13.0 Ventura | macOS 14 Sonoma oder neuer |
| Architektur | Apple Silicon (M1/M2/M3/M4) | Wie links |
| Arbeitsspeicher | 2 GB RAM | 4 GB+ |
| Speicherplatz | 500 MB | 1 GB (einschließlich OCR-Sprachpaketen) |
| Netzwerk | Nur für AI-Funktionen (DeepSeek API) | — |

> ⚠️ **Die aktuelle Release unterstützt nur Apple Silicon (arm64)**. Benutzer eines Intel-Macs müssen lokal bauen (siehe „Aus dem Quellcode bauen“ unten).

## Datenschutz und Berechtigungen

| Funktion | Benötigt Netzwerk |
|------|------------|
| PDF / Bilder / Text / OCR / Office / Seitenoperationen / Komprimierung / Verschlüsselung | ❌ Vollständig offline |
| AI-Zusammenfassung / Übersetzung / Markdown | ✅ Benötigt Netzwerk (ruft die DeepSeek API auf) |

Die App selbst **greift nicht von sich aus auf das Netzwerk zu** (außer bei den AI-Funktionen) und erhebt keinerlei Telemetrie oder Nutzerdaten. Die AI-Funktionen **laden das Original-PDF nicht hoch**; sie übermitteln ausschließlich den extrahierten reinen Text.

| Berechtigung | Zweck |
|------|------|
| **Dateilesen/-schreiben** (vom Benutzer autorisiert) | Eingabe-PDF/-Bilder auswählen, Ausgabeordner wählen |
| **Ausgehender Netzwerkzugriff** | Nur die AI-Funktionen, um die DeepSeek API zu erreichen |
| **Keychain-Zugriff** | Speicherung des DeepSeek API Keys |
| **Ausführung von Hilfswerkzeugen** | Aufruf der CLI im Bundle (pdftoppm / qpdf usw.) |

Die App arbeitet **ohne Sandbox** (die Sandbox ist deaktiviert, damit die gebündelten CLI-Werkzeuge ausgeführt werden können). Wenn Ihnen die Sicherheit wichtig ist, laden Sie das DMG nur aus der offiziellen Release herunter und führen Sie keine Builds unbekannter Herkunft aus.

## Häufige Fragen

**F: Beim Öffnen der heruntergeladenen App erscheint „Der Entwickler kann nicht verifiziert werden"?**
A: weil die App nicht von Apple signiert ist. Führen Sie den Befehl `xattr -cr` oben aus, um das Quarantäne-Attribut zu entfernen.

**F: Die Office-Konvertierung meldet „LibreOffice nicht gefunden"?**
A: Das bedeutet, dass keines der drei Programme Microsoft Office / iWork / LibreOffice auf Ihrem System installiert ist. Die Installation eines einzigen genügt.

**F: Kommt das OCR-Ergebnis unleserlich heraus?**
A: Prüfen Sie den OCR-Sprachparameter in den Einstellungen. Verwenden Sie `chi_sim` für vereinfachtes Chinesisch, `chi_tra` für traditionelles Chinesisch, `eng` für Englisch und verbinden Sie mehrere Sprachen mit `+` (zum Beispiel `chi_sim+eng`).

**F: Funktionieren die AI-Funktionen nicht?**
A: Sie müssen unter „Einstellungen → DeepSeek“ einen API Key konfigurieren. Anforderung: https://platform.deepseek.com/api_keys

**F: Startet die App nicht oder stürzt sie ab?**
A: Öffnen Sie „Einstellungen → Debug-Protokolle → Protokolle anzeigen“, um die letzten Fehler zu sehen, oder filtern Sie in der macOS Console.app nach dem Subsystem `com.local.pdfconverter`.

## Aus dem Quellcode bauen

> ⚠️ **Vor dem Start aus dem Quellcode müssen die CLI-Werkzeuge installiert sein**. `Resources/tools/` enthält im Repository nur eine
> README-Platzhalterdatei — die eigentlichen Werkzeug-Binaries werden von `Scripts/bundle-tools.sh` beim Veröffentlichen des DMG durch die CI in das App-Bundle gepackt.
> Wenn Sie das Repository klonen und direkt starten, sind im Bundle keine Werkzeuge enthalten; und falls diese auch nicht über Homebrew auf Ihrem Rechner
> installiert sind, meldet die App beim Start „Einige Werkzeuge sind nicht installiert“, und Funktionen wie PDF → Bilder / Text, Komprimierung,
> Verschlüsselung, OCR usw. scheitern mit dem Fehler „Lokales Werkzeug nicht gefunden“. Das ist das erwartete Verhalten und kein Bug.

```bash
# 1. Entwicklungsabhängigkeiten installieren (nötig beim Bauen aus dem Quellcode)
brew install poppler qpdf ghostscript tesseract
# (optional) Office-Konvertierung benötigt LibreOffice, aber OfficeAutomationEngine
# probiert zuerst eine vorhandene Microsoft-Office- oder Apple-iWork-Installation
brew install --cask libreoffice

# 2. Projekt öffnen
open PDFConverter.xcodeproj
# Xcode → Product → Run (Cmd+R)

# 3. Unit-Tests des Core-Pakets ausführen
cd Packages/PDFConverterCore && swift test

# 4. DMG paketieren (lokal)
./Scripts/bundle-tools.sh && ./Scripts/package-dmg.sh
```

## Projektarchitektur

Dies ist ein Open-Source-Projekt für **Lernen und Weiterentwicklung**: Der Aufbau ist klar und gut kommentiert, sodass Swift-/SwiftUI-Einsteiger die vollständige Architektur einer macOS-App nachvollziehen können.

```
**Geschichtete Architektur**: eine SwiftUI-App-Schicht (`PDFConverter`) über einem Swift-Package-Kern (`PDFConverterCore`), der CLI-Tools und das systemeigene PDFKit-Framework ansteuert. Das vollständige Diagramm steht in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
```

**Der zentrale Abstraktionspunkt ist eine austauschbare Engine**: Für eine neue Konvertierungsfunktion genügt es, eine `ConversionEngine` zu implementieren und in `EngineRegistry` zu registrieren — am bestehenden Code muss nichts geändert werden.

### Code-Navigation (Einsteigerleitfaden)

| Schritt | Datei | Lernziel |
|------|------|---------|
| 1 | `Packages/PDFConverterCore/.../ConversionType.swift` | Das Enum-Design für Konvertierungstypen und Kategorien verstehen |
| 2 | `Packages/PDFConverterCore/.../ConversionEngine.swift` | Das Kernprotokoll verstehen: Context, Result, Error |
| 3 | `Packages/PDFConverterCore/.../EngineRegistry.swift` | Dependency Injection und Engine-Registrierung verstehen |
| 4 | `Packages/PDFConverterCore/.../JobOrchestrator.swift` | Das Actor-Modell für die Aufgabenplanung verstehen |
| 5 | Ein beliebiges Engine (z. B. `PDFKitEngine.swift`) | Die konkrete Implementierung eines Engines verstehen |
| 6 | `PDFConverter/ViewModels/AppViewModel.swift` | Das MVVM-Muster und die Verwaltung des UI-Zustands verstehen |
| 7 | `PDFConverter/Views/ContentView.swift` | Die SwiftUI-Navigationsstruktur verstehen |
| 8 | `PDFConverter/Services/AI/AppLLMEngine.swift` | Den Ablauf der AI-Integration verstehen (Textextraktion → API → Ausgabe) |

Alle Quelldateien enthalten ausführliche Kommentare auf Chinesisch. Das vollständige Datenflussdiagramm, die Erläuterung der zentralen Pfade und die 6 Kern-Designgedanken finden Sie in **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**.

### Verteilung

Das Pushen eines Git-Tags im Format `v*` genügt, um GitHub Actions automatisch mit dem Bauen und dem Hochladen des DMG zu starten:

```bash
git tag v0.6.0
git push origin v0.6.0
```

Build-Ablauf: Homebrew-Abhängigkeiten installieren → CLI-Werkzeuge bündeln → `xcodebuild build` → `.app` extrahieren → `.dmg` erzeugen → in die Release hochladen. Der Workflow ist in [.github/workflows/release.yml](.github/workflows/release.yml) definiert.

## Dokumentation

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — Vollständige Architektur, Datenfluss und Designgedanken
- [web/README.md](web/README.md) — Vollständige API-Übersicht der Web-Version und Empfehlungen zur Härtung
- [CHANGELOG.md](CHANGELOG.md) — Änderungsprotokoll der Versionen

## Feedback

Wenn eine Konvertierung fehlschlägt, Sie sich eine neue Funktion wünschen oder einen Bug melden möchten, öffnen Sie gerne ein Issue:

- [Fehlerbericht](https://github.com/blackjaxx/PDFConverter/issues/new?template=bug-report.md)
- [Funktionswunsch](https://github.com/blackjaxx/PDFConverter/issues/new?template=feature-request.md)

## Lizenz

Dieses Projekt wird unter der [MIT License](LICENSE) veröffentlicht, für Lernen, Forschung und Weiterentwicklung.

Die mitgelieferten Werkzeuge von Dritten — Poppler, qpdf, Ghostscript, Tesseract usw. — unterliegen ihren jeweiligen Open-Source-Lizenzen. LibreOffice ist nicht im DMG enthalten; die Office-Konvertierungs-Engine versucht zuerst Microsoft Office oder Apple iWork, sofern eines davon bereits auf dem System installiert ist, und schlägt die Installation von LibreOffice erst dann vor, wenn keines der beiden verfügbar ist.
