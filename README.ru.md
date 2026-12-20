**🌐 Язык документации**

<div>
<a href="README.md" title="简体中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">简体中文</a>
<a href="README.zh-TW.md" title="繁體中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">繁體中文</a>
<a href="README.en.md" title="English" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">English</a>
<a href="README.ja.md" title="日本語" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">日本語</a>
<a href="README.ko.md" title="한국어" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">한국어</a>
<span title="Русский" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #0071e3; border-radius:12px; font-size:12px; font-weight:700; line-height:18px; color:#ffffff; background-color:#0071e3;">Русский</span>
<a href="README.fr.md" title="Français" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Français</a>
<a href="README.es.md" title="Español" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Español</a>
<a href="README.de.md" title="Deutsch" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Deutsch</a>
<a href="README.pt-BR.md" title="Português" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Português</a>
<a href="README.it.md" title="Italiano" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Italiano</a>
</div>

# PDF Converter

> [!WARNING]
> **⚠️ Пользуетесь v0.6.0 или старше? Срочно обновитесь до v0.6.1**
>
> В DMG v0.5.2 есть дефект упаковки: встроенные CLI-инструменты не
> запускаются из-за неверного пути к динамическим библиотекам, из-за чего
> **не работают PDF→изображение, PDF→текст, OCR и сжатие** (работают только
> объединение, разделение и шифрование). В v0.6.0 это исправлено.
>
> [⬇️ Скачать v0.6.1](https://github.com/blackjaxx/PDFConverter/releases/latest)

**PDF-конвертер в двух форматах: нативное macOS-приложение для настольных компьютеров + веб-версия, 27 типа конвертации (28 в веб-версии), работает офлайн.**

Перетащите PDF — получите изображения, текст, Word, Excel, PDF с возможностью поиска и Markdown. Настольная версия вообще не обращается к сети.

![Иконка приложения](docs/app-icon-preview.png)

![Интерфейс веб-версии](docs/web-ui.png)

[![macOS](https://img.shields.io/badge/macOS-13%2B-0071e3?style=flat)](https://www.apple.com/macos/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/blackjaxx/PDFConverter?style=flat)](https://github.com/blackjaxx/PDFConverter/stargazers)
[![Release](https://img.shields.io/github/v/release/blackjaxx/PDFConverter?label=Release&color=blue)](https://github.com/blackjaxx/PDFConverter/releases)

## Быстрый старт

**Настольная версия (macOS 13+)**: скачайте `.dmg` из [Releases](https://github.com/blackjaxx/PDFConverter/releases), перетащите его в папку `Applications`, затем:

```bash
xattr -cr /Applications/PDFConverter.app   # Снять карантинный флаг с неподписанного приложения
```

**Веб-версия (любая система, одна команда)**:

```bash
cd web && docker compose up -d --build
# открыть http://localhost:8000 в браузере
```

В образ Docker уже встроены Poppler / qpdf / Ghostscript / Tesseract / LibreOffice, всё работает «из коробки». Страница проекта: <https://blackjaxx.github.io/PDFConverter/>

<details>
<summary><b>💡 Размер образа: полный и облегчённый</b></summary>

Полный образ включает и LibreOffice, и Chromium — ради конвертации Office и HTML → PDF. Если нужны только PDF, берите облегчённый:

```bash
cd web && PDFCONV_DOCKERFILE=Dockerfile.slim docker compose up -d --build
```

| Образ | Размер | Что покрывает |
|---|---|---|
| `web/Dockerfile` | 972 MB | Все 27 типов конвертации |
| `web/Dockerfile.slim` | 323 MB | Без конвертации Office и HTML → PDF |

Экономия **649 МБ** (размер замеряет CI, а не прикидка). Облегчённому образу не нужна никакая настройка: типы, чей инструмент отсутствует, и так не показываются в интерфейсе.

</details>

### API веб-версии

FastAPI из коробки даёт интерактивную документацию — она доступна, как только поднялся контейнер:

| Эндпоинт | Что внутри |
|---|---|
| `http://localhost:8000/docs` | Swagger UI — каждый эндпоинт можно прямо вызвать |
| `http://localhost:8000/redoc` | ReDoc (удобнее читать) |
| `http://localhost:8000/openapi.json` | Спецификация OpenAPI (машиночитаемая, для других инструментов) |

```bash
# Выгрузить спецификацию и посмотреть список эндпоинтов
curl -s http://localhost:8000/openapi.json | python3 -c "import json,sys; print(*json.load(sys.stdin)['paths'], sep='\n')"

# Создать задачу конвертации (multipart-форма)
curl -X POST http://localhost:8000/api/jobs \
  -F "files=@input.pdf" \
  -F "type=pdfToPNG" \
  -F 'params={"dpi": "150"}'

# Посмотреть статус задачи и результаты
curl http://localhost:8000/api/jobs -H "X-Access-Token: <token>"
```

> ⚠️ **Для публичного развёртывания обязательно задайте `PDFCONV_ACCESS_TOKEN`** — иначе любой сможет вызывать ваш сервис конвертации и съедать диск.

## Два формата

|  | Настольная версия (SwiftUI) | Веб-версия (FastAPI + Docker) |
|---|---|---|
| Где выполняется | На вашем компьютере | Сервер / NAS / облачный хост |
| Интерфейс | Нативное приложение macOS | Браузер (в том числе на телефоне) |
| Установка | Скачать DMG | `docker compose up` |
| Офлайн | ✅ Полностью офлайн | Требуется доступность сервера |
| Для кого | Личное повседневное использование | Команда / совместная работа нескольких человек |

Веб-версия — это порт архитектуры B/S: движки конвертации один в один соответствуют настольной версии, а специфичные для macOS PDFKit и WebKit заменены соответственно на PyMuPDF и Chromium (Playwright). Веб-версия также является PWA, её можно установить на экран телефона.

Веб-версия дополнительно даёт: очередь задач (лимит параллелизма, прогресс в реальном времени через SSE, повтор при сбое), панели параметров для каждого типа (DPI / диапазон страниц / уровень сжатия / размер шрифта водяного знака / пресеты языков OCR), готовые к копированию команды установки, если нужного инструмента нет, аутентификацию по токену доступа.

![Панель инструментов](docs/web-toolbox.png)

### Часто используемые переменные окружения веб-версии

| Переменная | По умолчанию | Описание |
|------|------|------|
| `DEEPSEEK_API_KEY` | пусто | Серверный ключ для функций ИИ (если не задан, ключ вводится локально в интерфейсе) |
| `PDFCONV_ACCESS_TOKEN` | пусто | После настройки все запросы к API должны содержать токен (рекомендуется для размещения в открытом интернете) |
| `PDFCONV_UPLOAD_LIMIT_MB` | 100 | Максимальный размер одной загрузки |
| `PDFCONV_MAX_CONCURRENT` | 2 | Количество одновременно выполняемых задач конвертации |

Полный список API и рекомендации по усилению безопасности — в **[web/README.md](web/README.md)**.

## Матрица возможностей

| Категория | Поддерживаемые типы | Используемый движок |
|------|-----------|-----------|
| PDF → изображения | PNG / JPEG / TIFF | Poppler (pdftoppm) |
| изображения → PDF | PNG / JPEG → PDF | PDFKit (системный) |
| PDF → текст | извлечение простого текста | Poppler (pdftotext) |
| Office → PDF | Word / Excel / PPT | умная деградация: Microsoft Office → Apple iWork → LibreOffice |
| PDF → Office | Word / Excel | умная деградация: Microsoft Office → Apple iWork → LibreOffice |
| HTML → PDF | веб-страница в PDF | WebKit (WKWebView) |
| Работа со страницами | объединение / разделение / поворот | PDFKit + qpdf |
| Оптимизация | сжатие PDF | Ghostscript |
| Редактирование | добавление водяного знака | PDFKit |
| Безопасность | шифрование / расшифровка | qpdf (256-bit AES) |
| OCR | PDF с возможностью поиска | Tesseract |
| ИИ | краткое содержание / перевод / Markdown | DeepSeek Chat API |

> 💡 При любой ошибке показываются понятное сообщение и полные сведения из stderr. В разделе «Настройки → Просмотр журнала» можно увидеть последние 500 записей журнала прямо в приложении.

> 🌐 **Отличия движков веб-версии**: возможности совпадают с таблицей выше; при этом изображения→PDF / объединение / поворот / водяной знак реализованы на PyMuPDF
> (вместо специфичного для macOS PDFKit), взаимная конвертация Office всегда выполняется через LibreOffice headless (на сервере нет AppleScript),
> а HTML→PDF использует Chromium (Playwright).

## Встроенные инструменты (работают сразу)

В App Bundle и образ Docker уже входят следующие CLI-инструменты, **дополнительная установка не нужна**:

| Инструмент | Источник | Назначение |
|------|------|------|
| `pdftoppm` / `pdftotext` | Poppler | PDF → изображения / текст |
| `qpdf` | Qpdf | разделение / шифрование / расшифровка PDF |
| `gs` | Ghostscript | сжатие PDF |
| `tesseract` | Tesseract OCR | изображение PDF → PDF с возможностью поиска |
| `tessdata/*` | языковые пакеты Tesseract | chi_sim / eng и другие |

Следующие возможности **нужны только в момент использования** — приложение само обнаружит их и подскажет, что установить:

| Зависимость | Когда нужна | Как установить |
|------|---------|-----------|
| **Microsoft Office 365** | конвертация Office → PDF | используется автоматически, если уже куплена |
| **Apple iWork** (Pages/Numbers/Keynote) | конвертация Office → PDF | входит в систему или доступен бесплатно в App Store |
| **LibreOffice** | если не установлены ни то, ни другое | `brew install --cask libreoffice` |
| **DeepSeek API Key** | ИИ: краткое содержание / перевод / Markdown | указывается в «Настройки → DeepSeek» |

> 💡 **Конвертация документов Office использует умную деградацию**: сначала вызывается Microsoft Office → затем Apple iWork → и только в конце LibreOffice. Большинству пользователей устанавливать LibreOffice не нужно.

## Производительность

Конкуренты публикуют цифры (Stirling-PDF подчёркивает расход памяти), а у этого проекта бенчмарков не было вовсе — на вопросы «сколько секунд на страницу» и «сколько памяти» ответа не было. Теперь есть воспроизводимый бенчмарк:

```bash
Scripts/bench.sh          # полный прогон (10 страниц + 100 страниц)
```

| Бенчмарк | 10 страниц | 100 страниц | Пик памяти (10 / 100 страниц) | Инструмент |
|---|---|---|---|---|
| PDF → PNG | 2.38s | 22.62s | 69 / 80 MB | `pdftoppm` |
| Сжатие (пресет ebook) | 0.28s | 2.05s | 34 / 77 MB | `gs` |
| Линеаризация | 0.03s | 0.04s | 5 / 6 MB | `qpdf` |
| OCR: PDF с текстовым слоем | 15.30s | не измерено¹ | 128 MB | `pdftoppm` + `tesseract` |

> Окружение: раннер GitHub Actions на macOS (macOS 24.6 / arm64 / 3 ядра). Время растёт **почти линейно** с числом страниц (×10 страниц → ×9.5 времени).
> **OCR — главное узкое место**: из 15.30s на растеризацию приходится лишь 2.26s, а на постраничный Tesseract — 13.04s.
> ¹ OCR измеряется только на 10-страничном образце: 100 страниц идут больше двух минут, это не впихнуть в каждый запуск CI.
> «коэффициент сжатия 100%» — не баг: образец-скан (по одному JPEG на страницу), так что Ghostscriptу больше нечего ужимать, он лишь переупаковывает. Каждый запуск CI повторяет замер и складывает таблицу в артефакт, так что динамику чисел видно.

## Язык интерфейса

После изменения или добавления перевода проверьте согласованность набора ключей и плейсхолдеров во всех 11 языковых файлах:

```bash
python3 Scripts/verify_strings.py
```

Лендинг (`lang/*.js` — 11 языковых пакетов × 111 записей) — это отдельный ресурс со своим проверочным скриптом. Он проверяет набор и порядок ключей, дубликаты ключей, пустые значения, согласованность URL и плейсхолдеров, а также терминологию `AI` (запрещены отдельные написания `KI` / `IA`):

```bash
python3 Scripts/verify_lang_js.py
```

Веб-версия (`web/static/lang/*.js` — 11 языковых пакетов × 139 записей) проверяется третьим скриптом:

```bash
python3 Scripts/verify_web_lang.py
```

Проверьте разом все три набора ресурсов (настольное приложение / лендинг / веб-версия) и разметку продуктов Xcode:

```bash
Scripts/verify_all.sh
```

Все эти скрипты при успешной проверке завершаются с кодом `0`; общая база терминологии приведена в [docs/TERMINOLOGY.md](docs/TERMINOLOGY.md).

Настольное приложение поддерживает **11 языков интерфейса**. Переключайте в *Настройки → Язык интерфейса* — интерфейс обновляется мгновенно, перезапуск не нужен.

简体中文 · 繁體中文 · English · 日本語 · 한국어 · Русский · Français · Español · Deutsch · Português · Italiano

Выбранный язык сохраняется локально и восстанавливается при следующем запуске. Если язык не выбран явно, используется системный (упрощённый и традиционный китайский различаются автоматически). Все тексты находятся в `PDFConverter/Resources/*.lproj/Localizable.strings` — по 125 записей в каждом файле; PR с переводами приветствуются.

## Системные требования

| Пункт | Минимальная версия | Рекомендуемая версия |
|------|---------|-----------|
| Операционная система | macOS 13.0 Ventura | macOS 14 Sonoma или новее |
| Архитектура | Apple Silicon (M1/M2/M3/M4) | то же самое |
| Оперативная память | 2 GB RAM | 4 GB+ |
| Место на диске | 500 MB | 1 GB (включая языковые пакеты OCR) |
| Сеть | нужна только для функций ИИ (DeepSeek API) | — |

> ⚠️ **Текущий Release поддерживает только Apple Silicon (arm64)**. Пользователям Intel Mac нужно собрать проект локально (см. «Сборка из исходников» ниже).

## Приватность и разрешения

| Возможность | Нужен ли интернет |
|------|------------|
| PDF / изображения / текст / OCR / Office / работа со страницами / сжатие / шифрование | ❌ Полностью офлайн |
| ИИ: краткое содержание / перевод / Markdown | ✅ Нужен интернет (вызов DeepSeek API) |

Само приложение **никогда не обращается к сети** (кроме функций ИИ), телеметрии и сбора данных в нём нет. Функции ИИ **не загружают исходный PDF** — передаётся только извлечённый простой текст.

| Разрешение | Назначение |
|------|------|
| **Чтение и запись файлов** (с разрешения пользователя) | выбор входных PDF / изображений, выбор папки вывода |
| **Исходящие сетевые соединения** | только функции ИИ обращаются к DeepSeek API |
| **Доступ к Keychain** | хранение DeepSeek API Key |
| **Выполнение вспомогательных инструментов** | запуск CLI из Bundle (pdftoppm / qpdf и другие) |

Приложение **не использует песочницу** (песочница отключена, чтобы можно было запускать встроенные CLI-инструменты). Если вы обеспокоены безопасностью, скачивайте DMG только с официальной страницы Release и не запускайте сборки из непроверенных источников.

## Частые вопросы

**В: после загрузки появляется сообщение «Не удалось проверить разработчика»?**
О: приложение не подписано кодом Apple. Выполните указанную выше команду `xattr -cr`, чтобы снять карантинный атрибут.

**В: при конвертации документов Office возникает ошибка «LibreOffice не найден»?**
О: это означает, что в системе нет ни Microsoft Office, ни iWork, ни LibreOffice. Достаточно установить любой из них.

**В: результат OCR выглядит как нечитаемая каша?**
О: проверьте параметр языка OCR в настройках. Для китайского — `chi_sim`, для традиционного — `chi_tra`, для английского — `eng`, несколько языков соединяются через `+` (например, `chi_sim+eng`).

**В: функции ИИ не работают?**
О: нужно указать API Key в разделе «Настройки → DeepSeek». Адрес получения ключа: https://platform.deepseek.com/api_keys

**В: приложение падает с ошибкой при запуске?**
О: откройте «Настройки → Журнал отладки → Просмотр журнала», чтобы увидеть последние ошибки, или отфильтруйте по subsystem `com.local.pdfconverter` в macOS Console.app.

## Сборка из исходников

> ⚠️ **Перед запуском из исходников обязательно установите CLI-инструменты.** В репозитории в `Resources/tools/` лежит только README-заглушка —
> настоящие бинарные файлы инструментов добавляются в App Bundle скриптом `Scripts/bundle-tools.sh` при публикации DMG в CI.
> После простого клонирования во встроенных инструментах нет; если их также не установили через Homebrew,
> при запуске появится сообщение «некоторые инструменты не установлены», а функции PDF → изображения / текст, сжатие, шифрование, OCR и другие
> будут завершаться ошибкой «локальный инструмент не найден». Это ожидаемое поведение, а не ошибка.

```bash
# 1. Установить зависимости для разработки (обязательно при запуске из исходников)
brew install poppler qpdf ghostscript tesseract
# (опционально) для конвертации Office нужен LibreOffice, но OfficeAutomationEngine
# сначала попробует уже установленный Microsoft Office или Apple iWork
brew install --cask libreoffice

# 2. Открыть проект
open PDFConverter.xcodeproj
# Xcode → Product → Run (Cmd+R)

# 3. Запустить модульные тесты пакета Core
cd Packages/PDFConverterCore && swift test

# 4. Собрать DMG (локально)
./Scripts/bundle-tools.sh && ./Scripts/package-dmg.sh
```

## Архитектура проекта

Это открытый проект, рассчитанный на **обучение и повторную разработку**: продуманная архитектура и подробные комментарии делают его удобным для тех, кто начинает изучать Swift / SwiftUI, чтобы понять полное устройство приложения для macOS.

```
**Слоистая архитектура**: слой приложения SwiftUI (`PDFConverter`) поверх ядра на Swift Package (`PDFConverterCore`), которое управляет CLI-инструментами и системным фреймворком PDFKit. Полная схема — в [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
```

**Ключевая абстракция — подключаемые движки**: чтобы добавить новый тип конвертации, достаточно реализовать один `ConversionEngine` и зарегистрировать его в `EngineRegistry` — существующий код менять не нужно.

### Навигация по коду (руководство для новичков)

| Шаг | Файл | Что изучим |
|------|------|---------|
| 1 | `Packages/PDFConverterCore/.../ConversionType.swift` | как устроены перечисления типов конвертации и их классификация |
| 2 | `Packages/PDFConverterCore/.../ConversionEngine.swift` | ключевые протоколы: Context, Result, Error |
| 3 | `Packages/PDFConverterCore/.../EngineRegistry.swift` | внедрение зависимостей и регистрация движков |
| 4 | `Packages/PDFConverterCore/.../JobOrchestrator.swift` | модель планирования задач на основе Actor |
| 5 | любой Engine (например, `PDFKitEngine.swift`) | как реализован конкретный движок |
| 6 | `PDFConverter/ViewModels/AppViewModel.swift` | паттерн MVVM и управление состоянием UI |
| 7 | `PDFConverter/Views/ContentView.swift` | навигационная разметка SwiftUI |
| 8 | `PDFConverter/Services/AI/AppLLMEngine.swift` | как устроена интеграция ИИ (извлечение текста → API → результат) |

Весь исходный код снабжён подробными комментариями на китайском языке. Полная схема потоков данных, разбор ключевых путей и 6 основных идей проектирования — в **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**.

### Распространение

Достаточно отправить Git-тег вида `v*` — GitHub Actions автоматически соберёт проект и загрузит DMG:

```bash
git tag v0.6.0
git push origin v0.6.0
```

Порядок сборки: установка зависимостей через Homebrew → упаковка CLI-инструментов → `xcodebuild build` → извлечение `.app` → создание `.dmg` → загрузка в Release. Описание рабочего процесса — в [.github/workflows/release.yml](.github/workflows/release.yml).

## Документация

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — полная архитектура, потоки данных и идеи проектирования
- [web/README.md](web/README.md) — полный список API веб-версии и рекомендации по безопасности
- [CHANGELOG.md](CHANGELOG.md) — история изменений версий

## Обратная связь

Если конвертация не удалась, хотите предложить новую функцию или сообщить об ошибке — открывайте Issue:

- [Сообщение об ошибке](https://github.com/blackjaxx/PDFConverter/issues/new?template=bug-report.md)
- [Предложение функции](https://github.com/blackjaxx/PDFConverter/issues/new?template=feature-request.md)

## Лицензия

Проект распространяется по [MIT License](LICENSE) и предназначен для обучения, исследований и повторной разработки.

Включённые сторонние инструменты Poppler, qpdf, Ghostscript, Tesseract и другие распространяются по собственным лицензиям с открытым исходным кодом. LibreOffice не входит в DMG: движок конвертации Office сначала пробует имеющиеся в системе Microsoft Office или Apple iWork и предлагает установить LibreOffice, только если недоступны оба варианта.
