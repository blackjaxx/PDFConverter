**🌐 Langue de la documentation**

<div>
<a href="README.md" title="简体中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">简体中文</a>
<a href="README.zh-TW.md" title="繁體中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">繁體中文</a>
<a href="README.en.md" title="English" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">English</a>
<a href="README.ja.md" title="日本語" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">日本語</a>
<a href="README.ko.md" title="한국어" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">한국어</a>
<a href="README.ru.md" title="Русский" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Русский</a>
<span title="Français" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #0071e3; border-radius:12px; font-size:12px; font-weight:700; line-height:18px; color:#ffffff; background-color:#0071e3;">Français</span>
<a href="README.es.md" title="Español" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Español</a>
<a href="README.de.md" title="Deutsch" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Deutsch</a>
<a href="README.pt-BR.md" title="Português" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Português</a>
<a href="README.it.md" title="Italiano" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Italiano</a>
</div>

# PDF Converter

> [!WARNING]
> **⚠️ Vous utilisez v0.6.0 ou antérieur ? Passez immédiatement à v0.6.1**
>
> Le DMG v0.5.2 présente un défaut d'empaquetage : les outils CLI inclus ne
> démarrent pas à cause d'un chemin incorrect vers les bibliothèques
> dynamiques, ce qui casse **PDF→image, PDF→texte, OCR et compression**
> (seuls la fusion, le fractionnement et le chiffrement fonctionnent).
> v0.6.0 corrige ce problème.
>
> [⬇️ Télécharger v0.6.1](https://github.com/blackjaxx/PDFConverter/releases/latest)

**Convertisseur PDF à double forme : application de bureau native macOS + version web, 27 types de conversion (28 dans la version web), entièrement hors ligne.**

Déposez un PDF et exportez des images, du texte, des documents Word et Excel, des PDF cherchables, du Markdown — l'application de bureau n'accède jamais au réseau.

![Icône de l'application](docs/app-icon-preview.png)

![Interface de la version web](docs/web-ui.png)

[![macOS](https://img.shields.io/badge/macOS-13%2B-0071e3?style=flat)](https://www.apple.com/macos/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/blackjaxx/PDFConverter?style=flat)](https://github.com/blackjaxx/PDFConverter/stargazers)
[![Release](https://img.shields.io/github/v/release/blackjaxx/PDFConverter?label=Release&color=blue)](https://github.com/blackjaxx/PDFConverter/releases)

## Démarrage rapide

**Application de bureau (macOS 13+)** : téléchargez le `.dmg` depuis [Releases](https://github.com/blackjaxx/PDFConverter/releases), glissez-le dans `Applications`, puis :

```bash
xattr -cr /Applications/PDFConverter.app   # Supprimer le flag de quarantaine sur l'app non signée
```

**Version web (n'importe quel système, une seule commande)** :

```bash
cd web && docker compose up -d --build
# ouvrir http://localhost:8000 dans le navigateur
```

L'image Docker embarque déjà Poppler / qpdf / Ghostscript / Tesseract / LibreOffice : elle est prête à l'emploi. Page du projet : <https://blackjaxx.github.io/PDFConverter/>

<details>
<summary><b>💡 Taille de l'image : complète ou slim</b></summary>

L'image complète embarque LibreOffice et Chromium, ce qui couvre la conversion Office et HTML → PDF. Si vous ne traitez que des PDF, prenez l'image slim :

```bash
cd web && PDFCONV_DOCKERFILE=Dockerfile.slim docker compose up -d --build
```

| Image | Taille | Couverture |
|---|---|---|
| `web/Dockerfile` | 972 MB | Les 27 types de conversion |
| `web/Dockerfile.slim` | 323 MB | Sans conversion Office ni HTML → PDF |

**649 Mo** économisés (taille mesurée par la CI, pas estimée). L'image slim ne demande aucune configuration : les types dont l'outil manque sont déjà masqués dans l'interface.

</details>

### API de la version Web

FastAPI embarque une documentation interactive — disponible dès que le conteneur tourne :

| Point de terminaison | Contenu |
|---|---|
| `http://localhost:8000/docs` | Swagger UI — chaque endpoint est directement appelable |
| `http://localhost:8000/redoc` | ReDoc (plus confortable à lire) |
| `http://localhost:8000/openapi.json` | Spécification OpenAPI (lisible par machine, pour d'autres outils) |

```bash
# Exporter la spécification et voir les endpoints
curl -s http://localhost:8000/openapi.json | python3 -c "import json,sys; print(*json.load(sys.stdin)['paths'], sep='\n')"

# Créer une tâche de conversion (formulaire multipart)
curl -X POST http://localhost:8000/api/jobs \
  -F "files=@input.pdf" \
  -F "type=pdfToPNG" \
  -F 'params={"dpi": "150"}'

# Consulter l'état d'une tâche et ses résultats
curl http://localhost:8000/api/jobs -H "X-Access-Token: <token>"
```

> ⚠️ **Pour un déploiement public, définissez toujours `PDFCONV_ACCESS_TOKEN`** — sinon n'importe qui peut appeler votre service et saturer votre disque.

## Les deux formes

|  | Application de bureau (SwiftUI) | Version web (FastAPI + Docker) |
|---|---|---|
| Exécution | Sur la machine locale | Serveur / NAS / hébergeur cloud |
| Interface | Application macOS native | Navigateur (y compris mobile) |
| Installation | Téléchargement du DMG | `docker compose up` |
| Hors ligne | ✅ Entièrement hors ligne | Nécessite un serveur accessible |
| Idéal pour | Usage quotidien personnel | Équipes / partage entre plusieurs utilisateurs |

La version web est un portage B/S : ses moteurs de conversion correspondent un à un à ceux de l'application de bureau ; PDFKit et WebKit, propres à macOS, sont remplacés respectivement par PyMuPDF et Chromium (Playwright). La version web est également une PWA et peut être installée sur l'écran d'accueil d'un téléphone.

La version web fournit en plus : une file de tâches (limite de concurrence, progression en temps réel via SSE, nouvelle tentative en cas d'échec), des panneaux de paramètres par type (DPI / plage de pages / niveau de compression / taille du filigrane / préréglages de langue OCR), des commandes d'installation copiables quand un outil manque, et une authentification par jeton d'accès.

![Boîte à outils](docs/web-toolbox.png)

### Variables d'environnement courantes de la version web

| Variable | Défaut | Description |
|------|------|------|
| `DEEPSEEK_API_KEY` | Vide | Clé côté serveur pour les fonctions AI (si elle n'est pas définie, elle est saisie localement dans le front-end) |
| `PDFCONV_ACCESS_TOKEN` | Vide | Une fois définie, toutes les requêtes API doivent porter le jeton (recommandé pour un déploiement public) |
| `PDFCONV_UPLOAD_LIMIT_MB` | 100 | Taille maximale d'un envoi |
| `PDFCONV_MAX_CONCURRENT` | 2 | Nombre de conversions exécutées simultanément |

La liste complète des API et les recommandations de durcissement figurent dans **[web/README.md](web/README.md)**.

## Matrice des fonctionnalités

| Catégorie | Types pris en charge | Moteur utilisé |
|------|-----------|-----------|
| PDF → images | PNG / JPEG / TIFF | Poppler (pdftoppm) |
| Images → PDF | PNG / JPEG → PDF | PDFKit (natif du système) |
| PDF → texte | Extraction de texte brut | Poppler (pdftotext) |
| Office → PDF | Word / Excel / PPT | Repli intelligent : Microsoft Office → Apple iWork → LibreOffice |
| PDF → Office | Word / Excel | Repli intelligent : Microsoft Office → Apple iWork → LibreOffice |
| HTML → PDF | Page web vers PDF | WebKit (WKWebView) |
| Opérations sur les pages | Fusion / division / rotation | PDFKit + qpdf |
| Optimisation | Compression PDF | Ghostscript |
| Édition | Ajout d'un filigrane | PDFKit |
| Sécurité | Chiffrement / déchiffrement | qpdf (AES 256 bits) |
| OCR | PDF cherchable | Tesseract |
| AI | Résumé / traduction / Markdown | DeepSeek Chat API |

> 💡 En cas d'erreur, chaque fonction affiche un message clair accompagné du contenu complet de stderr. Réglages → Voir les journaux permet de consulter les 500 dernières entrées de journal dans l'application.

> 🌐 **Différences de moteur dans la version web** : les fonctionnalités correspondent au tableau ci-dessus ; images→PDF / fusion / rotation / filigrane sont implémentés par PyMuPDF
> (qui remplace PDFKit, propre à macOS), toutes les conversions Office passent par LibreOffice headless (pas d'AppleScript côté serveur),
> et HTML→PDF utilise Chromium (Playwright).

## Outils intégrés (prêts à l'emploi)

Le bundle de l'application et l'image Docker embarquent les outils CLI suivants, **sans installation supplémentaire** :

| Outil | Source | Usage |
|------|------|------|
| `pdftoppm` / `pdftotext` | Poppler | PDF → images / texte |
| `qpdf` | Qpdf | Division / chiffrement / déchiffrement de PDF |
| `gs` | Ghostscript | Compression PDF |
| `tesseract` | Tesseract OCR | PDF image → PDF cherchable |
| `tessdata/*` | Paquets de langue Tesseract | chi_sim / eng, etc. |

Les fonctionnalités suivantes **ne sont nécessaires que lorsque vous les utilisez** ; l'application les détecte automatiquement et propose de les installer :

| Dépendance | Quand elle est nécessaire | Installation |
|------|---------|-----------|
| **Microsoft Office 365** | Conversion Office → PDF | Utilisée automatiquement si vous la possédez déjà |
| **Apple iWork** (Pages/Numbers/Keynote) | Conversion Office → PDF | Livré avec le système ou téléchargement gratuit sur l'App Store |
| **LibreOffice** | Quand aucune des deux applications ci-dessus n'est installée | `brew install --cask libreoffice` |
| **Clé API DeepSeek** | Résumé / traduction / Markdown par AI | À saisir dans « Réglages → DeepSeek » |

> 💡 **La conversion de documents Office utilise un repli intelligent** : Microsoft Office est appelée en premier, puis Apple iWork, et enfin LibreOffice. La très grande majorité des utilisateurs n'a pas besoin d'installer LibreOffice.

## Performances

Les concurrents publient des chiffres (Stirling-PDF met en avant la mémoire) ; ce projet n'avait aucun benchmark, impossible de répondre à « combien de secondes par page » ou « combien de mémoire ». Il existe maintenant un benchmark reproductible :

```bash
Scripts/bench.sh          # exécution complète (10 pages + 100 pages)
```

| Benchmark | 10 pages | 100 pages | Mémoire de pointe (10 / 100 pages) | Outil |
|---|---|---|---|---|
| PDF → PNG | 2.38s | 22.62s | 69 / 80 MB | `pdftoppm` |
| Compression (préréglage ebook) | 0.28s | 2.05s | 34 / 77 MB | `gs` |
| Linéalisation | 0.03s | 0.04s | 5 / 6 MB | `qpdf` |
| OCR PDF interrogeable | 15.30s | non mesuré¹ | 128 MB | `pdftoppm` + `tesseract` |

> Environnement : runner macOS de GitHub Actions (macOS 24.6 / arm64 / 3 cœurs). Le temps croît **quasi linéairement** avec le nombre de pages (×10 pages → ×9.5 temps).
> **L'OCR est le goulot d'étranglement** : sur 15.30s, la rastérisation n'en prend que 2.26s, Tesseract page par page 13.04s.
> ¹ L'OCR n'est mesuré que sur l'échantillon de 10 pages : 100 pages prennent plus de deux minutes, trop pour chaque exécution de CI.
> « taux de compression 100 % » n'est pas un bug : l'échantillon est un scan (un JPEG par page), Ghostscript n'a plus rien à comprimer, il ne fait que ré-emballer. La CI refait la mesure à chaque run et range le tableau en artefact, pour suivre l'évolution.

## Langue de l'interface

Après modification ou ajout d'une traduction, vérifiez la cohérence des clés et des espaces réservés dans les 11 fichiers de langue :

```bash
python3 Scripts/verify_strings.py
```

La page de destination (`lang/*.js` — 11 packs de langue × 111 entrées) est une ressource distincte, avec son propre vérificateur. Il contrôle l'ensemble et l'ordre des clés, les clés en double, les valeurs vides, la cohérence des URL et des espaces réservés, ainsi que la terminologie `AI` (les écritures isolées `KI` / `IA` sont rejetées) :

```bash
python3 Scripts/verify_lang_js.py
```

La version web (`web/static/lang/*.js` — 11 packs de langue × 139 entrées) est vérifiée par un autre script :

```bash
python3 Scripts/verify_web_lang.py
```

Vérifiez en une seule fois les trois ensembles de ressources (application de bureau / page de destination / version web) et la disposition des produits Xcode :

```bash
Scripts/verify_all.sh
```

Tous ces scripts se terminent avec le code de sortie `0` en cas de succès ; la terminologie de référence est documentée dans [docs/TERMINOLOGY.md](docs/TERMINOLOGY.md).

L'application de bureau prend en charge **11 langues d'interface**. Changez-la à tout moment dans *Réglages → Langue de l'interface* — l'interface se met à jour instantanément, sans redémarrage.

简体中文 · 繁體中文 · English · 日本語 · 한국어 · Русский · Français · Español · Deutsch · Português · Italiano

Votre choix est enregistré localement et restauré au prochain lancement. Sans choix explicite, l'application suit la langue du système (chinois simplifié et traditionnel sont distingués automatiquement). Tous les textes se trouvent dans `PDFConverter/Resources/*.lproj/Localizable.strings` — 125 entrées par langue. Les PR ajoutant ou corrigeant une traduction sont bienvenues.

## Configuration requise

| Élément | Version minimale | Version recommandée |
|------|---------|-----------|
| Système d'exploitation | macOS 13.0 Ventura | macOS 14 Sonoma ou plus récent |
| Architecture | Apple Silicon (M1/M2/M3/M4) | Idem |
| Mémoire | 2 Go de RAM | 4 Go+ |
| Espace disque | 500 Mo | 1 Go (y compris les paquets de langue OCR) |
| Réseau | Uniquement pour les fonctions AI (API DeepSeek) | — |

> ⚠️ **La Release actuelle ne prend en charge que Apple Silicon (arm64)**. Les utilisateurs d'un Mac Intel doivent compiler localement (voir « Compiler depuis les sources » ci-dessous).

## Confidentialité et autorisations

| Fonctionnalité | Nécessite le réseau |
|------|------------|
| PDF / images / texte / OCR / Office / opérations sur les pages / compression / chiffrement | ❌ Entièrement hors ligne |
| Résumé / traduction / Markdown par AI | ✅ Nécessite le réseau (appel à l'API DeepSeek) |

L'application **ne se connecte pas d'elle-même au réseau** (hors fonctions AI) et ne collecte aucune donnée ni télémétrie. Les fonctions AI **n'envoyent pas le PDF d'origine** : seul le texte brut extrait est transmis.

| Autorisation | Usage |
|------|------|
| **Lecture/écriture de fichiers** (autorisée par l'utilisateur) | Choisir le PDF ou les images en entrée, choisir le dossier de sortie |
| **Accès réseau sortant** | Uniquement les fonctions AI, pour joindre l'API DeepSeek |
| **Accès au Keychain** | Stockage de la clé API DeepSeek |
| **Exécution des outils auxiliaires** | Lancement des CLI du bundle (pdftoppm / qpdf, etc.) |

L'application **n'est pas sandboxée** (le bac à sable est désactivé pour permettre l'exécution des outils CLI embarqués). Si vous avez des préoccupations de sécurité, téléchargez le DMG uniquement depuis la Release officielle et n'exécutez pas de versions d'origine inconnue.

## Questions fréquentes

**Q : « Le développeur ne peut pas être vérifié » à l'ouverture de l'application téléchargée ?**
R : L'application n'est pas signée par Apple. Exécutez la commande `xattr -cr` ci-dessus pour supprimer l'attribut de quarantaine.

**Q : La conversion d'un document Office échoue avec « LibreOffice introuvable » ?**
R : Cela signifie qu'aucun des trois logiciels Microsoft Office / iWork / LibreOffice n'est installé sur votre système. L'installation de l'un d'eux suffit.

**Q : Le résultat de l'OCR est-il illisible ?**
R : Vérifiez le paramètre de langue OCR dans les réglages. Utilisez `chi_sim` pour le chinois simplifié, `chi_tra` pour le chinois traditionnel, `eng` pour l'anglais, et reliez plusieurs langues avec `+` (par exemple `chi_sim+eng`).

**Q : Les fonctions AI ne fonctionnent-elles pas ?**
R : Vous devez configurer une clé API dans « Réglages → DeepSeek ». Demande de clé : https://platform.deepseek.com/api_keys

**Q : L'application plante au démarrage ou signale-t-elle une erreur ?**
R : Ouvrez « Réglages → Journaux de débogage → Voir les journaux » pour consulter les erreurs récentes, ou filtrez par sous-système `com.local.pdfconverter` dans Console.app sur macOS.

## Compiler depuis les sources

> ⚠️ **Les outils CLI doivent être installés avant de lancer l'application depuis les sources**. `Resources/tools/` ne contient dans le dépôt qu'un fichier
> README de remplacement — les vrais binaires des outils sont empaquetés dans le bundle par `Scripts/bundle-tools.sh` lors de la publication du DMG par la CI.
> Si vous clonez puis lancez directement, l'application n'embarque aucun outil ; et si votre machine n'en a pas non plus installé via Homebrew,
> elle signalera au démarrage « certains outils ne sont pas installés », et les fonctions PDF → images / texte, compression, chiffrement, OCR, etc.
> échoueront avec l'erreur « outil local introuvable ». C'est le comportement attendu, ce n'est pas un bogue.

```bash
# 1. Installer les dépendances de dev (requis pour lancer depuis les sources)
brew install poppler qpdf ghostscript tesseract
# (facultatif) La conversion Office nécessite LibreOffice, mais OfficeAutomationEngine
# essaiera d'abord une installation Microsoft Office ou Apple iWork existante
brew install --cask libreoffice

# 2. Ouvrir le projet
open PDFConverter.xcodeproj
# Xcode → Product → Run (Cmd+R)

# 3. Exécuter les tests unitaires du paquet Core
cd Packages/PDFConverterCore && swift test

# 4. Empaqueter le DMG (local)
./Scripts/bundle-tools.sh && ./Scripts/package-dmg.sh
```

## Architecture du projet

Il s'agit d'un projet open source destiné à **l'apprentissage et au développement secondaire** : la conception est claire et les commentaires détaillés, ce qui le rend accessible aux débutants en Swift / SwiftUI pour lire et comprendre l'architecture complète d'une application macOS.

```
**Architecture en couches** : une couche app SwiftUI (`PDFConverter`) au-dessus d'un cœur en Swift Package (`PDFConverterCore`), qui pilote les outils CLI et le framework PDFKit système. Le diagramme complet est dans [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
```

**L'abstraction centrale est un moteur interchangeable** : pour ajouter une nouvelle conversion, il suffit d'implémenter un `ConversionEngine` et de l'enregistrer dans `EngineRegistry`, sans modifier le code existant.

### Navigation dans le code (guide du débutant)

| Étape | Fichier | Objectif d'apprentissage |
|------|------|---------|
| 1 | `Packages/PDFConverterCore/.../ConversionType.swift` | Comprendre la conception de l'énumération des types et catégories de conversion |
| 2 | `Packages/PDFConverterCore/.../ConversionEngine.swift` | Comprendre le protocole central : Context, Result, Error |
| 3 | `Packages/PDFConverterCore/.../EngineRegistry.swift` | Comprendre l'injection de dépendances et l'enregistrement des moteurs |
| 4 | `Packages/PDFConverterCore/.../JobOrchestrator.swift` | Comprendre le modèle de planification de tâches avec les Actors |
| 5 | Un moteur au choix (par exemple `PDFKitEngine.swift`) | Comprendre l'implémentation concrète d'un moteur |
| 6 | `PDFConverter/ViewModels/AppViewModel.swift` | Comprendre le modèle MVVM et la gestion de l'état de l'interface |
| 7 | `PDFConverter/Views/ContentView.swift` | Comprendre la structure de navigation SwiftUI |
| 8 | `PDFConverter/Services/AI/AppLLMEngine.swift` | Comprendre le flux d'intégration de l'AI (extraction du texte → API → sortie) |

Tous les fichiers source contiennent des commentaires détaillés en chinois. Le diagramme complet des flux de données, l'explication des chemins clés et les 6 idées de conception centrale figurent dans **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**.

### Distribution

Il suffit de pousser une étiquette Git au format `v*` pour déclencher la compilation automatique et le dépôt du DMG par GitHub Actions :

```bash
git tag v0.6.0
git push origin v0.6.0
```

Chaîne de compilation : installation des dépendances Homebrew → empaquetage des outils CLI → `xcodebuild build` → extraction de l'application `.app` → génération du `.dmg` → dépôt dans la Release. Le workflow est défini dans [.github/workflows/release.yml](.github/workflows/release.yml).

## Documentation

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — Architecture complète, flux de données et idées de conception
- [web/README.md](web/README.md) — Liste complète des API de la version web et recommandations de durcissement
- [CHANGELOG.md](CHANGELOG.md) — Journal des versions

## Retours

En cas d'échec de conversion, si vous souhaitez proposer une nouvelle fonctionnalité ou signaler un bogue, n'hésitez pas à ouvrir une issue :

- [Rapport de bogue](https://github.com/blackjaxx/PDFConverter/issues/new?template=bug-report.md)
- [Demande de fonctionnalité](https://github.com/blackjaxx/PDFConverter/issues/new?template=feature-request.md)

## Licence

Ce projet est publié sous [MIT License](LICENSE), à des fins d'apprentissage, de recherche et de développement secondaire.

Les outils tiers embarqués — Poppler, qpdf, Ghostscript, Tesseract, etc. — restent soumis à leurs propres licences open source. LibreOffice n'est pas inclus dans le DMG ; le moteur de conversion Office tente d'abord Microsoft Office ou Apple iWork si l'un des deux est déjà installé sur le système, et ne propose d'installer LibreOffice que lorsque ni l'un ni l'autre n'est disponible.
