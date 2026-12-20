**🌐 Idioma de la documentación**

<div>
<a href="README.md" title="简体中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">简体中文</a>
<a href="README.zh-TW.md" title="繁體中文" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">繁體中文</a>
<a href="README.en.md" title="English" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">English</a>
<a href="README.ja.md" title="日本語" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">日本語</a>
<a href="README.ko.md" title="한국어" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">한국어</a>
<a href="README.ru.md" title="Русский" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Русский</a>
<a href="README.fr.md" title="Français" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Français</a>
<span title="Español" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #0071e3; border-radius:12px; font-size:12px; font-weight:700; line-height:18px; color:#ffffff; background-color:#0071e3;">Español</span>
<a href="README.de.md" title="Deutsch" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Deutsch</a>
<a href="README.pt-BR.md" title="Português" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Português</a>
<a href="README.it.md" title="Italiano" style="display:inline-block; padding:3px 12px; margin:0 8px 6px 0; border:1px solid #d0d7de; border-radius:12px; font-size:12px; font-weight:500; line-height:18px; color:#57606a; background-color:#f6f8fa; text-decoration:none;">Italiano</a>
</div>

# PDF Converter

> [!WARNING]
> **⚠️ ¿Usas v0.6.0 o anterior? Actualiza a v0.6.1 de inmediato**
>
> El DMG de v0.5.2 tiene un defecto de empaquetado: las herramientas CLI
> incluidas no arrancan por una ruta incorrecta de las bibliotecas dinámicas,
> lo que rompe **PDF→imagen, PDF→texto, OCR y compresión** (solo funcionan
> combinar, dividir y cifrar). v0.6.0 lo corrige.
>
> [⬇️ Descargar v0.6.1](https://github.com/blackjaxx/PDFConverter/releases/latest)

**Convertidor PDF de doble forma: aplicación de escritorio nativa para macOS + versión web, 27 tipos de conversión (28 en la versión web), totalmente sin conexión.**

Arrastra un PDF y exporta imágenes, texto, Word, Excel, PDF con búsqueda, Markdown: la aplicación de escritorio nunca accede a la red.

![Icono de la aplicación](docs/app-icon-preview.png)

![Interfaz de la versión web](docs/web-ui.png)

[![macOS](https://img.shields.io/badge/macOS-13%2B-0071e3?style=flat)](https://www.apple.com/macos/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/blackjaxx/PDFConverter?style=flat)](https://github.com/blackjaxx/PDFConverter/stargazers)
[![Release](https://img.shields.io/github/v/release/blackjaxx/PDFConverter?label=Release&color=blue)](https://github.com/blackjaxx/PDFConverter/releases)

## Inicio rápido

**Aplicación de escritorio (macOS 13+)**: descarga el `.dmg` desde [Releases](https://github.com/blackjaxx/PDFConverter/releases), arrástralo a `Applications` y luego:

```bash
xattr -cr /Applications/PDFConverter.app   # Quitar la marca de cuarentena de la app sin firmar
```

**Versión web (cualquier sistema, un solo comando)**:

```bash
cd web && docker compose up -d --build
# abrir http://localhost:8000 en el navegador
```

La imagen de Docker ya incluye Poppler / qpdf / Ghostscript / Tesseract / LibreOffice, por lo que está lista para usar sin más. Página del proyecto: <https://blackjaxx.github.io/PDFConverter/>

<details>
<summary><b>💡 Tamaño de imagen: completa o slim</b></summary>

La imagen completa incluye LibreOffice y Chromium, lo que cubre la conversión de Office y HTML → PDF. Si solo manejas PDF, usa la imagen slim:

```bash
cd web && PDFCONV_DOCKERFILE=Dockerfile.slim docker compose up -d --build
```

| Imagen | Tamaño | Cobertura |
|---|---|---|
| `web/Dockerfile` | 972 MB | Los 27 tipos de conversión |
| `web/Dockerfile.slim` | 323 MB | Sin conversión de Office ni HTML → PDF |

Ahorra **649 MB** (tamaño medido por CI, no estimado). La imagen slim no requiere ninguna configuración: los tipos cuya herramienta falta ya se ocultan en la interfaz.

</details>

### API de la versión Web

FastAPI incluye documentación interactiva — disponible en cuanto arranca el contenedor:

| Endpoint | Contenido |
|---|---|
| `http://localhost:8000/docs` | Swagger UI — cada endpoint se puede probar directamente |
| `http://localhost:8000/redoc` | ReDoc (mejor para leer) |
| `http://localhost:8000/openapi.json` | Especificación OpenAPI (legible por máquina, para otras herramientas) |

```bash
# Exportar la especificación y ver los endpoints
curl -s http://localhost:8000/openapi.json | python3 -c "import json,sys; print(*json.load(sys.stdin)['paths'], sep='\n')"

# Crear un trabajo de conversión (formulario multipart)
curl -X POST http://localhost:8000/api/jobs \
  -F "files=@input.pdf" \
  -F "type=pdfToPNG" \
  -F 'params={"dpi": "150"}'

# Consultar el estado del trabajo y sus resultados
curl http://localhost:8000/api/jobs -H "X-Access-Token: <token>"
```

> ⚠️ **Para despliegues públicos, define siempre `PDFCONV_ACCESS_TOKEN`** — si no, cualquiera puede llamar a tu servicio y agotar tu disco.

## Las dos formas

|  | Aplicación de escritorio (SwiftUI) | Versión web (FastAPI + Docker) |
|---|---|---|
| Ejecución | En el equipo local | Servidor / NAS / host en la nube |
| Interfaz | Aplicación nativa de macOS | Navegador (también en el móvil) |
| Instalación | Descargar el DMG | `docker compose up` |
| Sin conexión | ✅ Totalmente sin conexión | Requiere un servidor accesible |
| Ideal para | Uso diario personal | Equipos / uso compartido por varias personas |

La versión web es una portabilidad B/S: sus motores de conversión se corresponden uno a uno con los de la aplicación de escritorio; PDFKit y WebKit, exclusivos de macOS, se sustituyen por PyMuPDF y Chromium (Playwright) respectivamente. La versión web es además una PWA y puede instalarse en la pantalla de inicio del móvil.

La versión web ofrece además: una cola de tareas (límite de concurrencia, progreso en tiempo real mediante SSE, reintento tras un fallo), paneles de parámetros por tipo (DPI / rango de páginas / nivel de compresión / tamaño de la marca de agua / preajustes de idioma OCR), comandos de instalación copiables cuando falta una herramienta y autenticación mediante token de acceso.

![Caja de herramientas](docs/web-toolbox.png)

### Variables de entorno habituales de la versión web

| Variable | Predeterminado | Descripción |
|------|------|------|
| `DEEPSEEK_API_KEY` | Vacía | Clave de servidor para las funciones de AI (si no se define, se introduce localmente en el frontend) |
| `PDFCONV_ACCESS_TOKEN` | Vacía | Una vez definida, todas las peticiones a la API deben incluir el token (recomendado en despliegues públicos) |
| `PDFCONV_UPLOAD_LIMIT_MB` | 100 | Tamaño máximo de subida por operación |
| `PDFCONV_MAX_CONCURRENT` | 2 | Número de tareas de conversión ejecutadas a la vez |

La referencia completa de la API y las recomendaciones de endurecimiento se encuentran en **[web/README.md](web/README.md)**.

## Matriz de funcionalidades

| Categoría | Tipos admitidos | Motor utilizado |
|------|-----------|-----------|
| PDF → imágenes | PNG / JPEG / TIFF | Poppler (pdftoppm) |
| Imágenes → PDF | PNG / JPEG → PDF | PDFKit (nativo del sistema) |
| PDF → texto | Extracción de texto sin formato | Poppler (pdftotext) |
| Office → PDF | Word / Excel / PPT | Degradación inteligente: Microsoft Office → Apple iWork → LibreOffice |
| PDF → Office | Word / Excel | Degradación inteligente: Microsoft Office → Apple iWork → LibreOffice |
| HTML → PDF | Página web a PDF | WebKit (WKWebView) |
| Operaciones de página | Combinar / dividir / rotar | PDFKit + qpdf |
| Optimización | Compresión de PDF | Ghostscript |
| Edición | Añadir marca de agua | PDFKit |
| Seguridad | Cifrar / descifrar | qpdf (AES de 256 bits) |
| OCR | PDF con búsqueda | Tesseract |
| AI | Resumen / traducción / Markdown | DeepSeek Chat API |

> 💡 Ante cualquier error se muestra un mensaje claro junto con el detalle completo de stderr. Ajustes → Ver registros permite consultar los 500 registros más recientes dentro de la app.

> 🌐 **Diferencias de motor en la versión web**: las funcionalidades coinciden con la tabla anterior; imagen→PDF / combinar / rotar / marca de agua los implementa PyMuPDF
> (en lugar de PDFKit, exclusivo de macOS), las conversiones entre formatos de Office pasan uniformemente por LibreOffice headless (sin AppleScript en el servidor),
> y HTML→PDF usa Chromium (Playwright).

## Herramientas integradas (listas para usar)

El app bundle y la imagen de Docker incluyen las siguientes herramientas de CLI, **sin instalación adicional**:

| Herramienta | Origen | Uso |
|------|------|------|
| `pdftoppm` / `pdftotext` | Poppler | PDF → imágenes / texto |
| `qpdf` | Qpdf | Dividir / cifrar / descifrar PDF |
| `gs` | Ghostscript | Compresión de PDF |
| `tesseract` | Tesseract OCR | PDF de imagen → PDF con búsqueda |
| `tessdata/*` | Paquetes de idioma de Tesseract | chi_sim / eng, etc. |

Las siguientes funciones **solo hacen falta cuando las utilizas**; la app las detecta automáticamente y ofrece instalarlas:

| Dependencia | Cuándo hace falta | Cómo instalarla |
|------|---------|-----------|
| **Microsoft Office 365** | Conversión Office → PDF | Se usa automáticamente si ya la tienes |
| **Apple iWork** (Pages/Numbers/Keynote) | Conversión Office → PDF | Incluido en el sistema o descarga gratuita en la App Store |
| **LibreOffice** | Cuando no está instalado ninguno de los dos anteriores | `brew install --cask libreoffice` |
| **Clave de API de DeepSeek** | Resumen / traducción / Markdown con AI | Se introduce en «Ajustes → DeepSeek» |

> 💡 **La conversión de documentos de Office utiliza una degradación inteligente**: primero se intenta Microsoft Office, luego Apple iWork y por último LibreOffice. La gran mayoría de los usuarios no necesita instalar LibreOffice.

## Rendimiento

Los competidores dan cifras (Stirling-PDF destaca el consumo de memoria); este proyecto no tenía ningún benchmark, así que no había respuesta a «cuántos segundos por página» ni «cuánta memoria». Ahora hay un benchmark reproducible:

```bash
Scripts/bench.sh          # ejecución completa (10 páginas + 100 páginas)
```

| Benchmark | 10 páginas | 100 páginas | Memoria pico (10 / 100 páginas) | Herramienta |
|---|---|---|---|---|
| PDF → PNG | 2.38s | 22.62s | 69 / 80 MB | `pdftoppm` |
| Compresión (perfil ebook) | 0.28s | 2.05s | 34 / 77 MB | `gs` |
| Linealización | 0.03s | 0.04s | 5 / 6 MB | `qpdf` |
| OCR PDF con texto buscable | 15.30s | sin medir¹ | 128 MB | `pdftoppm` + `tesseract` |

> Entorno: runner macOS de GitHub Actions (macOS 24.6 / arm64 / 3 núcleos). El tiempo crece **casi linealmente** con las páginas (×10 páginas → ×9.5 tiempo).
> **El OCR es el cuello de botella con diferencia**: de 15.30s, la rasterización son solo 2.26s y Tesseract página a página 13.04s.
> ¹ El OCR se mide solo sobre la muestra de 10 páginas: 100 páginas tardan más de dos minutos, demasiado para cada ejecución de CI.
> «100% de ratio de compresión» no es un error: la muestra es un escaneo (un JPEG por página), así que a Ghostscript no le queda nada que comprimir, solo reempaqueta. La CI repite la medición en cada run y guarda la tabla como artefacto, para seguir la evolución.

## Idioma de la interfaz

Tras modificar o añadir una traducción, verifica la coherencia de las claves y los marcadores de posición en los 11 archivos de idioma:

```bash
python3 Scripts/verify_strings.py
```

La página de aterrizaje (`lang/*.js`: 11 paquetes de idioma × 111 entradas) es un recurso independiente y tiene su propio verificador. Comprueba el conjunto y el orden de las claves, las claves duplicadas, los valores vacíos, la coherencia de las URL y los marcadores de posición, además de la terminología `AI` (se rechazan las grafías sueltas `KI` / `IA`):

```bash
python3 Scripts/verify_lang_js.py
```

La versión web (`web/static/lang/*.js`: 11 paquetes de idioma × 139 entradas) se verifica con otro script:

```bash
python3 Scripts/verify_web_lang.py
```

Verifica de una vez los tres conjuntos de recursos (aplicación de escritorio / página de aterrizaje / versión web) y la disposición de los productos de Xcode:

```bash
Scripts/verify_all.sh
```

Todos estos scripts terminan con el código de salida `0` cuando la comprobación es correcta; consulta [docs/TERMINOLOGY.md](docs/TERMINOLOGY.md) para la base terminológica compartida.

La aplicación de escritorio admite **11 idiomas de interfaz**. Cambíelo en *Ajustes → Idioma de la interfaz* — la interfaz se actualiza al instante, sin reiniciar.

简体中文 · 繁體中文 · English · 日本語 · 한국어 · Русский · Français · Español · Deutsch · Português · Italiano

La elección se guarda localmente y se restaura en el siguiente inicio. Sin una elección explícita, la app sigue el idioma del sistema (distingue automáticamente entre chino simplificado y tradicional). Todos los textos están en `PDFConverter/Resources/*.lproj/Localizable.strings` — 125 entradas por idioma. Las PR que añadan o corrijan traducciones son bienvenidas.

## Requisitos del sistema

| Elemento | Versión mínima | Versión recomendada |
|------|---------|-----------|
| Sistema operativo | macOS 13.0 Ventura | macOS 14 Sonoma o posterior |
| Arquitectura | Apple Silicon (M1/M2/M3/M4) | Igual |
| Memoria | 2 GB de RAM | 4 GB+ |
| Espacio en disco | 500 MB | 1 GB (incluidos los paquetes de idioma OCR) |
| Red | Solo para las funciones de AI (API de DeepSeek) | — |

> ⚠️ **La Release actual solo admite Apple Silicon (arm64)**. Los usuarios de un Mac Intel deben compilar localmente (consulta «Compilar desde el código fuente» más abajo).

## Privacidad y permisos

| Función | ¿Necesita red? |
|------|------------|
| PDF / imágenes / texto / OCR / Office / operaciones de página / compresión / cifrado | ❌ Totalmente sin conexión |
| Resumen / traducción / Markdown con AI | ✅ Necesita red (llama a la API de DeepSeek) |

La propia app **no accede a la red por iniciativa propia** (salvo las funciones de AI) y no recopila ninguna telemetría ni datos. Las funciones de AI **no suben el PDF original**: solo envían el texto sin formato extraído.

| Permiso | Uso |
|------|------|
| **Lectura/escritura de archivos** (autorizado por el usuario) | Elegir el PDF o las imágenes de entrada, elegir la carpeta de salida |
| **Acceso de red saliente** | Solo las funciones de AI, para llegar a la API de DeepSeek |
| **Acceso al Keychain** | Almacenar la clave de API de DeepSeek |
| **Ejecución de herramientas auxiliares** | Invocar las CLI incluidas en el bundle (pdftoppm / qpdf, etc.) |

La app **no usa sandbox** (el sandbox está desactivado para poder ejecutar las herramientas de CLI incluidas). Si te preocupa la seguridad, descarga el DMG solo desde la Release oficial y no ejecutes versiones de origen desconocido.

## Preguntas frecuentes

**P: Al abrir la app descargada aparece «no se puede verificar el desarrollador»**
R: porque la app no está firmada por Apple. Ejecuta el comando `xattr -cr` de arriba para eliminar el atributo de cuarentena.

**P: La conversión de documentos de Office falla con «no se encontró LibreOffice»**
R: significa que en tu sistema no está instalado ninguno de los tres: Microsoft Office, iWork o LibreOffice. Instalar cualquiera de ellos es suficiente.

**P: El resultado del OCR sale ilegible**
R: revisa el parámetro de idioma OCR en los ajustes. Usa `chi_sim` para chino simplificado, `chi_tra` para chino tradicional, `eng` para inglés y une varios idiomas con `+` (por ejemplo `chi_sim+eng`).

**P: Las funciones de AI no funcionan**
R: tienes que configurar una clave de API en «Ajustes → DeepSeek». Se solicita en: https://platform.deepseek.com/api_keys

**P: La app se cierra al arrancar o da error**
R: abre «Ajustes → Registros de depuración → Ver registros» para ver los últimos errores, o filtra por el subsistema `com.local.pdfconverter` en la Console.app de macOS.

## Compilar desde el código fuente

> ⚠️ **Antes de ejecutar desde el código fuente debes instalar las herramientas de CLI**. `Resources/tools/` solo contiene en el repositorio un archivo
> README de marcador de posición: los binarios reales de las herramientas los empaqueta `Scripts/bundle-tools.sh` en el app bundle cuando la CI publica el DMG.
> Si clonas y ejecutas directamente, la app no incluye herramientas; y si tampoco las tienes instaladas mediante Homebrew en tu equipo,
> avisará al arrancar de que «faltan algunas herramientas», y funciones como PDF → imágenes / texto, compresión, cifrado, OCR, etc.
> fallarán con el error «no se encontró la herramienta local». Es el comportamiento esperado, no es un error.

```bash
# 1. Instalar las dependencias de desarrollo (necesario al ejecutar desde el código)
brew install poppler qpdf ghostscript tesseract
# (opcional) La conversión de Office necesita LibreOffice, pero OfficeAutomationEngine
# probará primero una instalación existente de Microsoft Office o Apple iWork
brew install --cask libreoffice

# 2. Abrir el proyecto
open PDFConverter.xcodeproj
# Xcode → Product → Run (Cmd+R)

# 3. Ejecutar las pruebas unitarias del paquete Core
cd Packages/PDFConverterCore && swift test

# 4. Empaquetar el DMG (local)
./Scripts/bundle-tools.sh && ./Scripts/package-dmg.sh
```

## Arquitectura del proyecto

Este es un proyecto de código abierto pensado para **el aprendizaje y el desarrollo secundario**: el diseño es claro y está bien comentado, por lo que resulta adecuado para que los principiantes de Swift / SwiftUI lean y entiendan la arquitectura completa de una app de macOS.

```
**Arquitectura por capas**: una capa de app SwiftUI (`PDFConverter`) sobre un núcleo Swift Package (`PDFConverterCore`), que controla las herramientas CLI y el framework PDFKit del sistema. El diagrama completo está en [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
```

**La abstracción central es un motor intercambiable**: para añadir una nueva función de conversión basta con implementar un `ConversionEngine` y registrarlo en `EngineRegistry`, sin tocar el código existente.

### Navegación por el código (guía para principiantes)

| Paso | Archivo | Objetivo de aprendizaje |
|------|------|---------|
| 1 | `Packages/PDFConverterCore/.../ConversionType.swift` | Entender el diseño del enum de tipos y categorías de conversión |
| 2 | `Packages/PDFConverterCore/.../ConversionEngine.swift` | Entender el protocolo central: Context, Result, Error |
| 3 | `Packages/PDFConverterCore/.../EngineRegistry.swift` | Entender la inyección de dependencias y el registro de motores |
| 4 | `Packages/PDFConverterCore/.../JobOrchestrator.swift` | Entender el modelo de planificación de tareas con Actors |
| 5 | Cualquier motor (por ejemplo `PDFKitEngine.swift`) | Entender la implementación concreta de un motor |
| 6 | `PDFConverter/ViewModels/AppViewModel.swift` | Entender el patrón MVVM y la gestión del estado de la interfaz |
| 7 | `PDFConverter/Views/ContentView.swift` | Entender la estructura de navegación de SwiftUI |
| 8 | `PDFConverter/Services/AI/AppLLMEngine.swift` | Entender el flujo de integración de la AI (extracción de texto → API → salida) |

Todos los archivos fuente incluyen comentarios detallados en chino. El diagrama completo del flujo de datos, la explicación de las rutas clave y las 6 ideas centrales de diseño están en **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**.

### Distribución

Basta con subir una etiqueta de Git con el formato `v*` para que GitHub Actions construya y suba el DMG automáticamente:

```bash
git tag v0.6.0
git push origin v0.6.0
```

Flujo de compilación: instalación de dependencias de Homebrew → empaquetado de las herramientas de CLI → `xcodebuild build` → extracción del `.app` → generación del `.dmg` → subida a la Release. El workflow está definido en [.github/workflows/release.yml](.github/workflows/release.yml).

## Documentación

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — Arquitectura completa, flujo de datos e ideas de diseño
- [web/README.md](web/README.md) — Referencia completa de la API de la versión web y recomendaciones de endurecimiento
- [CHANGELOG.md](CHANGELOG.md) — Registro de cambios de las versiones

## Comentarios

Si una conversión falla, quieres proponer una nueva función o quieres informar de un error, abre un issue sin ninguna duda:

- [Informe de error](https://github.com/blackjaxx/PDFConverter/issues/new?template=bug-report.md)
- [Propuesta de función](https://github.com/blackjaxx/PDFConverter/issues/new?template=feature-request.md)

## Licencia

Este proyecto se publica bajo la [MIT License](LICENSE), para fines de aprendizaje, investigación y desarrollo secundario.

Las herramientas de terceros incluidas — Poppler, qpdf, Ghostscript, Tesseract, etc. — se rigen por sus respectivas licencias de código abierto. LibreOffice no está incluido en el DMG; el motor de conversión de Office intenta primero Microsoft Office o Apple iWork si ya están instalados en el sistema, y solo propone instalar LibreOffice cuando ninguno de los dos está disponible.
