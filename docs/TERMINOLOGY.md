# 跨版本术语基线（Cross-version terminology baseline）

> 用途：桌面版 `PDFConverter/Resources/<loc>.lproj/Localizable.strings` 与 Web 版 `web/static/index.html`
> 是同一产品的两个界面，**同一概念必须用同一个词**。本文档是二者共用的术语对照表。
>
> 维护责任：
> - 桌面版术语以 `.strings` 为准（11 语种，`Scripts/verify_strings.py` 自动校验）
> - Web 版术语以本文档「§2 Web 专有字符串」为准（en/fr/de/es 由 strings-westeurope 提供基线）
>
> 任何一方改动术语，请同步另一方。

---

## §0 保留词（Reserved terms — 禁止翻译）

以下 token 在所有语言、所有版本中必须**逐字保留**：

| Token | 说明 |
|---|---|
| `AI` | 不可翻译。`type.ai` 必须逐字为 `AI (DeepSeek)`，其余文案统一用 `AI`，**禁止**写成 `KI` / `IA` 等各语言异写 |
| `DeepSeek` / `LibreOffice` / `Microsoft Office` / `Apple iWork` | 品牌名 |
| `Console.app` / `Scripts/bundle-tools.sh` / `Resources/tools` | 工具与路径 |
| `pdftotext` / `OCR` / `PDF` / `PNG` / `JPEG` / `TIFF` / `HTML` / `Markdown` | 文件格式与技术标识 |
| `Word` / `Excel` / `PPT` | 文件格式 |
| `API Key` / `API Base URL` | 技术字段名 |
| `deepseek-chat` | 模型名 |
| `com.local.pdfconverter` | macOS 日志 subsystem 标识 |
| `https://www.libreoffice.org/download/` | URL |
| `PDFConverter.app/Contents/Resources/tools/` | 路径 |

> **AI 的历史决议**：de/es/fr 早期版本曾使用本地化的 `KI` / `IA`，后因 `type.ai` 必须逐字保留、
> 导致同一界面出现 `AI (DeepSeek)` 与 `KI-Zusammenfassung (DeepSeek)` 混排，已统一为 `AI`。
> 校验脚本 `Scripts/verify_strings.py` 的 `AI_FORMS` 已收紧为 `{"AI"}`，回归即报错。

---

## §1 桌面版 → Web 版共有概念

桌面版 `.strings` 的 key 已含这批概念，Web 版应直接复用同款措辞。
（左列是 key，中列是中文原文，右三列是我负责的 en/fr/de/es 实际译文，**以 `.strings` 为准**。）

| key | 中文 | en | fr | de | es |
|---|---|---|---|---|---|
| `section.jobQueue` | 任务队列 | Job Queue | File de tâches | Auftragswarteschlange | Cola de tareas |
| `action.clearCompleted` | 清空已完成 | Clear Completed | Effacer les tâches terminées | Abgeschlossene entfernen | Borrar las completadas |
| `action.clearAll` | 清空全部（含运行中） | Clear All (Including Running) | Tout effacer (y compris en cours) | Alles entfernen (auch laufende) | Borrar todo (incluidas las en curso) |
| `queue.empty` | 暂无任务 | No jobs | Aucune tâche | Keine Aufträge | No hay tareas |
| `dropzone.chooseFile` | 或点击选择文件 | or click to choose a file | ou cliquez pour choisir un fichier | oder klicken, um eine Datei auszuwählen | o haz clic para elegir un archivo |
| `action.startConvert` | 开始转换 | Start Conversion | Lancer la conversion | Konvertierung starten | Iniciar conversión |
| `section.parameters` | 参数 | Parameters | Paramètres | Parameter | Parámetros |
| `action.reset` | 重置 | Reset | Réinitialiser | Zurücksetzen | Restablecer |
| `options.noParams` | 此类型无需额外参数 | No extra parameters required for this type | Aucun paramètre supplémentaire requis pour ce type | Für diesen Typ sind keine zusätzlichen Parameter erforderlich | Este tipo no requiere parámetros adicionales |
| `action.retry` | 重试 | Retry | Réessayer | Erneut versuchen | Reintentar |
| `action.clear` | 清空 | Clear | Effacer | Löschen | Borrar |
| `action.save` | 保存 | Save | Enregistrer | Sichern | Guardar |
| `action.close` | 关闭 | Close | Fermer | Schließen | Cerrar |
| `action.refresh` | 刷新 | Refresh | Actualiser | Aktualisieren | Actualizar |
| `action.copy` | 复制 | Copy | Copier | Kopieren | Copiar |
| `action.details` | 详情 | Details | Détails | Details | Detalles |
| `action.viewFullError` | 查看完整错误 | View Full Error | Voir l'erreur complète | Vollständigen Fehler anzeigen | Ver el error completo |
| `label.outputFolder` | 输出文件夹 | Output Folder | Dossier de destination | Ausgabeordner | Carpeta de salida |
| `label.selectedFiles` | 已选文件 ({0}) | Selected Files ({0}) | Fichiers sélectionnés ({0}) | Ausgewählte Dateien ({0}) | Archivos seleccionados ({0}) |
| `error.noDetails` | 此错误未提供详细信息 | No further details were provided for this error | Aucun détail supplémentaire n'a été fourni pour cette erreur | Zu diesem Fehler wurden keine weiteren Details angegeben | No se proporcionó más información sobre este error |
| `type.mergePDF` | 合并 PDF | Merge PDF | Fusionner des PDF | PDFs zusammenführen | Combinar PDFs |
| `type.pdfToImage` | PDF → 图片 | PDF → Image | PDF → Image | PDF → Bild | PDF → Imagen |
| `type.imageToPDF` | 图片 → PDF | Image → PDF | Image → PDF | Bild → PDF | Imagen → PDF |
| `type.pdfToText` | PDF → 文本 | PDF → Text | PDF → Texte | PDF → Text | PDF → Texto |
| `type.officeToPDF` | Office → PDF | Office → PDF | Office → PDF | Office → PDF | Office → PDF |
| `type.pdfToOffice` | PDF → Office | PDF → Office | PDF → Office | PDF → Office | PDF → Office |
| `type.htmlToPDF` | 网页 | Web Page | Page web | Webseite | Página web |
| `type.ocr` | OCR | OCR | OCR | OCR | OCR |
| `type.ai` | AI (DeepSeek) | AI (DeepSeek) | AI (DeepSeek) | AI (DeepSeek) | AI (DeepSeek) |
| `type.pdfAISummary` | AI 摘要 (DeepSeek) | AI Summary (DeepSeek) | Résumé AI (DeepSeek) | AI-Zusammenfassung (DeepSeek) | Resumen con AI (DeepSeek) |
| `type.pdfAITranslate` | AI 翻译 (DeepSeek) | AI Translation (DeepSeek) | Traduction AI (DeepSeek) | AI-Übersetzung (DeepSeek) | Traducción con AI (DeepSeek) |
| `type.pdfAIToMarkdown` | AI → Markdown (DeepSeek) | AI → Markdown (DeepSeek) | AI → Markdown (DeepSeek) | AI → Markdown (DeepSeek) | AI → Markdown (DeepSeek) |

### 1.1 `type.*` 命名空间在两端语义不同（对照时勿按 key 名硬套）

桌面版的 `type.*` 是**分类与具体类型混在同一命名空间**；Web 版把分类拆到了 `cat.*`，`type.*` 专指具体类型：

| | 分类（类别名） | 具体类型（类型名） |
|---|---|---|
| 桌面版 `.strings` | `type.pdfToImage` / `type.htmlToPDF` / `type.ai` / `type.ocr` 等 12 个 | `type.compressPDF` / `type.mergePDF` / `type.pdfAISummary` 等 11 个 |
| Web 版 `lang/*.js` | `cat.pdfToImage` / `cat.htmlToPDF` / `cat.ai` / `cat.ocr` 等 15 个 | `type.pdfToPNG` / `type.compressPDF` / `type.pdfAISummary` 等 23 个 |

因此：

- 桌面版 `type.htmlToPDF` =「网页」是**分类**语义 → 对应 Web 版 `cat.htmlToPDF`；
- Web 版 `type.htmlToPDF` =「HTML → PDF」是**具体类型**语义，桌面版没有同名 key（该类型在桌面版归入 `type.htmlToPDF` 这个分类）。
- **对应关系以 Web 版为准**：桌面版分类 key → Web 版 `cat.*`；桌面版具体类型 key → Web 版同名 `type.*`。
- Web 版的 `type.*` / `cat.*` 全部由后端 `web/app/catalog.py` **运行时拼出**（`name_key = f"type.{t.key}"`，`labelKey` / `optionKeys` 同理），前端用 `tr(nameKey, …)` 取值。静态 grep 前端源码**找不到**这些 key，做「孤儿 key」检查时必须按 catalog 的实际 key 集合判定，否则会大面积误报。
- 同理，JS 对象字面量映射（如 `pending: 'status.pending'`）与三元分支里的 key（如 `tr(t.multiple ? 'drop.hintTypesMulti' : 'drop.hintTypes')`）也不是 `t()` 直接调用，只按 `\bt\(|\tr\(` 抓引用同样会漏。

---

## §2 Web 专有字符串基线（en / fr / de / es）

Web 版独有的界面文案。**en/fr/de/es 已给出基线译文**，其他语种请按同一语气自行对齐。
引号规范：en/es 用 `"`，fr 用 `« »`，de 用 `„ "`（各语言排版惯例）。

### 2.1 布局与导航

| 中文 | en | fr | de | es |
|---|---|---|---|---|
| PDF转换（页面标题） | PDF Conversion | Conversion PDF | PDF-Konvertierung | Conversión PDF |
| 切换类型 | Switch Type | Changer de type | Typ wechseln | Cambiar tipo |
| 侧边栏 | Sidebar | Barre latérale | Seitenleiste | Barra lateral |
| 主面板 | Main Panel | Panneau principal | Hauptbereich | Panel principal |
| 任务队列 | Job Queue | File de tâches | Auftragswarteschlange | Cola de tareas |
| 环境与工具 | Environment & Tools | Environnement et outils | Umgebung und Werkzeuge | Entorno y herramientas |
| 官方网站 | Official Website | Site officiel | Offizielle Website | Sitio web oficial |
| 官网 ↗ | Official Site ↗ | Site officiel ↗ | Offizielle Website ↗ | Sitio oficial ↗ |

### 2.2 转换操作

| 中文 | en | fr | de | es |
|---|---|---|---|---|
| 开始转换 | Start Conversion | Lancer la conversion | Konvertierung starten | Iniciar conversión |
| 拖拽文件到此处 | Drop files here | Déposez vos fichiers ici | Dateien hierher ziehen | Arrastra los archivos aquí |
| 或点击选择文件 | or click to choose a file | ou cliquez pour choisir un fichier | oder klicken, um eine Datei auszuwählen | o haz clic para elegir un archivo |
| 添加文件并点击「开始转换」 | Add files and click "Start Conversion" | Ajoutez des fichiers et cliquez sur « Lancer la conversion » | Fügen Sie Dateien hinzu und klicken Sie auf „Konvertierung starten“ | Añade archivos y haz clic en «Iniciar conversión» |
| 转换完成后在右侧任务队列中点击文件名下载。任务与输出文件保存在服务器，移除任务时一并删除。 | After conversion, click the file name in the job queue on the right to download it. Jobs and output files are stored on the server and are deleted when you remove a job. | Une fois la conversion terminée, cliquez sur le nom du fichier dans la file de tâches à droite pour le télécharger. Les tâches et les fichiers de sortie sont conservés sur le serveur et supprimés lorsque vous retirez une tâche. | Nach der Konvertierung können Sie die Datei über ihren Namen in der Auftragswarteschlange rechts herunterladen. Aufträge und Ausgabedateien werden auf dem Server gespeichert und beim Entfernen eines Auftrags mitgelöscht. | Tras la conversión, haz clic en el nombre del archivo de la cola de tareas de la derecha para descargarlo. Las tareas y los archivos de salida se guardan en el servidor y se eliminan al quitar una tarea. |
| 已加入任务队列 | Added to the job queue | Ajouté à la file de tâches | Zur Auftragswarteschlange hinzugefügt | Añadido a la cola de tareas |
| 移除任务 | Remove Job | Retirer la tâche | Auftrag entfernen | Quitar tarea |
| 移除 | Remove | Retirer | Entfernen | Quitar |
| 已跳过不支持的文件： | Skipped unsupported files: | Fichiers non pris en charge ignorés : | Nicht unterstützte Dateien übersprungen: | Se omitieron los archivos no admitidos: |
| 合并 PDF 至少需要 2 个文件 | Merging PDFs requires at least 2 files | La fusion de PDF nécessite au moins 2 fichiers | Das Zusammenführen von PDFs erfordert mindestens 2 Dateien | Combinar PDF requiere al menos 2 archivos |
| 页码范围无效：起始页大于结束页 | Invalid page range: the start page is greater than the end page | Plage de pages invalide : la page de début est supérieure à la page de fin | Ungültiger Seitenbereich: Die Startseite liegt nach der Endseite | Intervalo de páginas no válido: la página inicial es mayor que la final |
| 提交失败: | Submit failed: | Échec de l'envoi : | Übermittlung fehlgeschlagen: | Error al enviar: |
| 未知错误 | Unknown error | Erreur inconnue | Unbekannter Fehler | Error desconocido |

### 2.3 参数面板

| 中文 | en | fr | de | es |
|---|---|---|---|---|
| 参数 | Parameters | Paramètres | Parameter | Parámetros |
| 重置 | Reset | Réinitialiser | Zurücksetzen | Restablecer |
| 此类型无需额外参数 | No extra parameters required for this type | Aucun paramètre supplémentaire requis pour ce type | Für diesen Typ sind keine zusätzlichen Parameter erforderlich | Este tipo no requiere parámetros adicionales |
| 第 {0} 页 — {1} 页 | Page {0} — {1} | Page {0} — {1} | Seite {0} — {1} | Página {0} — {1} |
| 末页 | Last page | Dernière page | Letzte Seite | Última página |
| 参数已重置 | Parameters reset | Paramètres réinitialisés | Parameter zurückgesetzt | Parámetros restablecidos |
| 已选文件 ({0}) | Selected Files ({0}) | Fichiers sélectionnés ({0}) | Ausgewählte Dateien ({0}) | Archivos seleccionados ({0}) |

### 2.4 任务状态与时间

`STATUS_LABEL` 映射（对应后端 `pending/running/completed/failed/cancelled`）：

| 状态 | en | fr | de | es |
|---|---|---|---|---|
| 等待 | Waiting | En attente | Wartend | En espera |
| 进行中 | Running | En cours | In Bearbeitung | En curso |
| 完成 | Completed | Terminé | Abgeschlossen | Completado |
| 失败 | Failed | Échec | Fehlgeschlagen | Fallido |
| 已取消 | Cancelled | Annulé | Abgebrochen | Cancelado |

`relTime` 相对时间（注意原文是字符串拼接，译文需自带前导空格）：

| 中文 | en | fr | de | es |
|---|---|---|---|---|
| 刚刚 | just now | à l'instant | gerade eben | ahora mismo |
| {0} 分钟前 | {0} min ago | il y a {0} min | vor {0} Min. | hace {0} min |
| {0} 小时前 | {0} h ago | il y a {0} h | vor {0} Std. | hace {0} h |
| {0} 天前 | {0} d ago | il y a {0} j | vor {0} T. | hace {0} d |

> 建议把 `relTime` 改成模板函数（如 `tpl('rel.minutes', {0})`），避免拼接语序问题。

### 2.5 错误与详情

| 中文 | en | fr | de | es |
|---|---|---|---|---|
| （无详细信息） | (No further details) | (Aucun détail supplémentaire) | (Keine weiteren Details) | (Sin más detalles) |
| ↻ 重试 | ↻ Retry | ↻ Réessayer | ↻ Erneut versuchen | ↻ Reintentar |
| 点击复制 | Click to Copy | Cliquez pour copier | Zum Kopieren klicken | Haz clic para copiar |
| 已复制： | Copied: | Copié : | Kopiert: | Copiado: |
| 复制失败，请手动选择文本 | Copy failed. Please select the text manually. | Échec de la copie, veuillez sélectionner le texte manuellement. | Kopieren fehlgeschlagen. Bitte wählen Sie den Text manuell aus. | Error al copiar. Selecciona el texto manualmente. |

### 2.6 DeepSeek Key

| 中文 | en | fr | de | es |
|---|---|---|---|---|
| DeepSeek API Key | DeepSeek API Key | DeepSeek API Key | DeepSeek API Key | DeepSeek API Key |
| 获取 | Get | Obtenir | Abrufen | Obtener |
| 清除 | Clear | Effacer | Löschen | Borrar |
| 保存 | Save | Enregistrer | Sichern | Guardar |
| 关闭 (Esc) | Close (Esc) | Fermer (Échap) | Schließen (Esc) | Cerrar (Esc) |
| AI 摘要 / 翻译 / 转 Markdown 需要 DeepSeek Key（{0}）。Key 仅保存在你浏览器的 localStorage，并只在你提交 AI 任务时随请求发送给本服务。 | AI Summary / Translation / Markdown conversion requires a DeepSeek Key ({0}). The key is stored only in your browser's localStorage and is sent with the request only when you submit an AI job. | AI Summary / Translation / Markdown conversion nécessite une clé DeepSeek ({0}). La clé est conservée uniquement dans le localStorage de votre navigateur et n'est envoyée avec la requête que lorsque vous soumettez une tâche IA. | Die KI-Zusammenfassung / -Übersetzung / -Markdown-Konvertierung benötigt einen DeepSeek Key ({0}). Der Key wird ausschließlich im localStorage Ihres Browsers gespeichert und nur beim Absenden eines KI-Auftrags mit der Anfrage gesendet. | La conversión a resumen / traducción / Markdown con AI requiere una DeepSeek Key ({0}). La clave se guarda solo en el localStorage de tu navegador y se envía con la solicitud únicamente cuando envías una tarea de AI. |
| 使用此功能需要 DeepSeek API Key，点此配置（仅存于浏览器本地）。 | This feature requires a DeepSeek API Key. Configure it here (stored only in your browser). | Cette fonctionnalité nécessite une clé d'API DeepSeek. Configurez-la ici (stockée uniquement dans votre navigateur). | Diese Funktion benötigt einen DeepSeek API Key. Hier konfigurieren (nur lokal im Browser gespeichert). | Esta función requiere una DeepSeek API Key. Configúrala aquí (solo se guarda en tu navegador). |
| 需 Key | Key Required | Clé requise | Schlüssel nötig | Requiere clave |

### 2.7 工具与环境

| 中文 | en | fr | de | es |
|---|---|---|---|---|
| 刷新 | Refresh | Actualiser | Aktualisieren | Actualizar |
| 重新扫描 | Rescan | Réanalyser | Erneut scannen | Volver a escanear |
| 已重新扫描环境 | Environment rescanned | Environnement réanalysé | Umgebung neu gescannt | Entorno reexplorado |
| {0}/{1} 可用 | {0}/{1} available | {0}/{1} disponibles | {0}/{1} verfügbar | {0}/{1} disponibles |
| 已安装 | Installed | Installé | Installiert | Instalado |
| 需安装 | Install Required | Installation requise | Installation nötig | Requiere instalación |
| 复制 | Copy | Copier | Kopieren | Copiar |
| 此功能需要 {0}（{1}），服务器未安装。安装并重启服务后自动点亮： | This feature requires {0} ({1}), which is not installed on the server. Install it and restart the service to enable it: | Cette fonctionnalité nécessite {0} ({1}), qui n'est pas installé sur le serveur. Installez-le et redémarrez le service pour l'activer : | Diese Funktion benötigt {0} ({1}), das auf dem Server nicht installiert ist. Installieren Sie es und starten Sie den Dienst neu, um es zu aktivieren: | Esta función requiere {0} ({1}), que no está instalado en el servidor. Instálalo y reinicia el servicio para activarlo: |
| 部分工具未安装（{0}），相关功能不可用。展开右下角「环境与工具」可复制安装命令。 | Some tools are not installed ({0}), so the related features are unavailable. Expand "Environment & Tools" at the bottom right to copy the install commands. | Certains outils ne sont pas installés ({0}), les fonctionnalités correspondantes sont indisponibles. Dépliez « Environnement et outils » en bas à droite pour copier les commandes d'installation. | Einige Tools sind nicht installiert ({0}), die zugehörigen Funktionen sind daher nicht verfügbar. Klappen Sie unten rechts „Umgebung und Werkzeuge“ auf, um die Installationsbefehle zu kopieren. | Algunas herramientas no están instaladas ({0}), por lo que sus funciones no están disponibles. Expande «Entorno y herramientas» abajo a la derecha para copiar los comandos de instalación. |
| 安装后重启服务即可自动识别（本地开发：重启 uvicorn；Docker：重新 build）。 | Restart the service after installing to detect it automatically (local development: restart uvicorn; Docker: rebuild). | Redémarrez le service après l'installation pour le détecter automatiquement (développement local : redémarrez uvicorn ; Docker : reconstruisez). | Nach der Installation den Dienst neu starten, damit er automatisch erkannt wird (lokal: uvicorn neu starten; Docker: neu bauen). | Reinicia el servicio tras instalar para que se detecte automáticamente (desarrollo local: reinicia uvicorn; Docker: reconstruye). |

### 2.8 PWA 安装提示

| 中文 | en | fr | de | es |
|---|---|---|---|---|
| 📲 安装到手机桌面 | 📲 Install to Home Screen | 📲 Installer sur l'écran d'accueil | 📲 Auf dem Homescreen installieren | 📲 Instalar en la pantalla de inicio |
| 已安装到桌面 | Installed to Desktop | Installé sur le Bureau | Auf dem Desktop installiert | Instalado en el escritorio |
| ✅ 已以应用模式运行（桌面图标打开）。 | ✅ Running in app mode (open it from the desktop icon). | ✅ Exécution en mode application (ouvrez-le depuis l'icône du Bureau). | ✅ Läuft im App-Modus (über das Desktop-Symbol öffnen). | ✅ En ejecución en modo aplicación (ábrelo desde el icono del escritorio). |
| 📲 iOS 安装方式：Safari 打开本页 → 分享 → 「添加到主屏幕」。 | 📲 iOS install: open this page in Safari → Share → "Add to Home Screen". | 📲 Installation sur iOS : ouvrez cette page dans Safari → Partager → « Sur l'écran d'accueil ». | 📲 Installation unter iOS: Diese Seite in Safari öffnen → Teilen → „Zum Homescreen hinzufügen“. | 📲 Instalación en iOS: abre esta página en Safari → Compartir → «Añadir a pantalla de inicio». |
| 📲 Android：点侧边栏「安装到手机桌面」，或等 Chrome 弹出安装提示。需 HTTPS 或 localhost 环境。 | 📲 Android: tap "Install to Home Screen" in the sidebar, or wait for Chrome to show the install prompt. Requires HTTPS or localhost. | 📲 Android : appuyez sur « Installer sur l'écran d'accueil » dans la barre latérale, ou attendez l'invite d'installation de Chrome. Nécessite HTTPS ou localhost. | 📲 Android: Tippen Sie in der Seitenleiste auf „Auf dem Homescreen installieren“ oder warten Sie auf die Installationsaufforderung von Chrome. Erfordert HTTPS oder localhost. | 📲 Android: pulsa «Instalar en la pantalla de inicio» en la barra lateral o espera el aviso de instalación de Chrome. Requiere HTTPS o localhost. |

---

## §3 校验

```bash
# 桌面版 11 语种一致性（key/占位符/结构/保留词/AI 术语）
python3 Scripts/verify_strings.py

# 门面页 lang/*.js 11 语种一致性（含 AI 术语与 URL 校验）
python3 Scripts/verify_lang_js.py

# Xcode 工程 lproj 布局与磁盘一致
python3 Scripts/verify_lproj_layout.py
```

三个脚本均以退出码 0 表示通过。

> `verify_lang_js.py` 已内置 AI 术语检查：任何语言包出现独立词 `KI` / `IA` 即 FAIL，
> 且基准语言含 `AI` 的 key，所有语言包都必须保留 `AI` 原文 —— 与 §0 的约定一致。
> 它同时检查 README：正文出现独立词 `KI` / `IA` 即 FAIL（反引号内代码片段与围栏代码块
> 不参与判定，「禁止 `KI` / `IA` 异写」这类反例引用不会误伤），且每个 README 都必须
> 写明校验命令与本文档链接 —— 用于检测多语言镜像漏写。

---

## §3.5 命名空间分工与同名不同义

三套资产各有命名空间，**跨端复用文案时要看清语义**：

| 命名空间 | 桌面端 `.strings` | 门面页 `lang/*.js` | Web 版 `web/static/lang/*.js` |
|---|---|---|---|
| 分类（侧边栏分组） | `type.*` 中的一部分（`type.pdfToImage`、`type.compress`、`type.pageOps`、`type.edit`、`type.security`、`type.ai`…） | `table.*` | `cat.*` |
| 具体类型（菜单项） | `type.*` 中的另一部分（`type.mergePDF`、`type.compressPDF`…） | `table.*` | `type.*` |
| 通用动作 | `action.*` / `section.*` | `nav.*` / `form.*` / `table.*` | `btn.*` / `section.*` / `action.*` |

### ⚠ 已知的同名不同义

`type.htmlToPDF` 在两个界面含义不同：

| 界面 | 值 | 语义 |
|---|---|---|
| 桌面端 | `网页` | **分类**（HTML→PDF 归在这一组） |
| Web 版 | `HTML → PDF` | **具体类型** |

两者各自内部都自洽，但**跨端直接复用会取错值**。桌面端若要提供 Web 版的语义，
应新增独立的 `cat.htmlToPDF` 而不是复用 `type.htmlToPDF`。

其余 3 处同名不同义属于**合理的上下文差异**，不是冲突：
`action.retry`（Web 版带 ↻ 图标符）、`error.noDetails`（措辞不同）、
`queue.emptyHint`（桌面端用 `{0}` 占位符引用按钮名，Web 版直接内联）。

---

## §4 维护约定（踩过的坑）

这几条都是实际返工换来的，改文案/加语言时照做能省很多时间。

### 4.1 回归测试必须带 assert

用 `str.replace()` 植入测试数据时，**旧串一旦不匹配就会静默失败，测试假绿**。
所有植入操作前必须 `assert old in s`：

```python
assert old in s, "未匹配到待植入的旧文案"
s = s.replace(old, new)
```

### 4.2 术语检查要「双向」

只检查「基准含某符号 → 译文必须含」是不够的：基准为 0、译文凭空多出符号不会被发现。
本项目的 `table.r12.c2` 用 ` / ` 表示并列输出类型、` → ` 表示流水线先后，
箭头数变了语义就变了。所以箭头数必须**双向**核对：译文 == 基准。

### 4.3 同 section 术语一致性按「基准驱动」

「基准整组都含该术语」时才要求组内一致（如 `privacy.2` 基准 2/2 含 AI → 组内必须一致）。
「以译文实际出现为准」不可取——那会给 `table.r12.c2`（AI 的输出类型列表）也加上 AI，属语义错误。

### 4.4 中文残留判定用「源串黑名单」，不用「出现 CJK 即失败」

日语/韩语合法使用汉字。用 zh-CN 源串作黑名单（译文中出现源串原样片段才算残留）才准确。

### 4.5 不译项是「格式/品牌/符号」，不是「所有看起来像英文的词」

`PDF → PNG`、`OCR`、`DeepSeek API Key`、`,`（分隔符）在所有语言里都保持原样。
判断标准是**这个词本身是否是语言相关**，而不是「是否含拉丁字母」。

### 4.6 跨端术语必须同步

桌面版 `.strings`、门面页 `lang/*.js`、Web 版 `web/static/lang/*.js` 是同一个产品的三个界面。
任一处改了术语，另外两处要同步 —— 这也是本文档存在的原因。

