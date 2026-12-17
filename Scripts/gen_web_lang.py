# -*- coding: utf-8 -*-
"""生成 PDFConverter Web 版 11 语种语言包（web/static/lang/<code>.js）+ manifest 语言数据。

════════════════════════════════════════════════════════════════════════════
⚠ 本脚本是「源」，web/static/lang/*.js 是「产物」
════════════════════════════════════════════════════════════════════════════

改译文请改本脚本，然后重新运行本脚本生成 .js 文件 —— **不要直接手改 .js**，
否则下次重新生成会把你的修改覆盖掉。

之所以采用「源脚本 + 产物」而非手写 11 个 .js：
- 11 个语言包共 139 个 key，手写极易出现键顺序漂移（而键顺序是校验项之一）
- 译文在同一个文件里横向对照，翻译时能直接看到 11 种语言并排，改一处容易发现
  其余 10 处的口径不一致
- 新增 key 时只需在 T 字典里加一行，11 个语言包同步拿到

用法：
  python3 Scripts/gen_web_lang.py          # 生成到 web/static/lang/
  python3 Scripts/gen_web_lang.py --check  # 只比对现有 .js 与本脚本是否一致，不写入

键 → 11 种语言的译文数组（顺序固定）：
  zh-CN, zh-TW, en, ja, ko, ru, fr, es, de, pt-BR, it

译文基线：docs/TERMINOLOGY.md（§1 桌面版共用概念 + §2 Web 专有字符串）。
en/fr/de/es 严格对齐基线；其余语种按同一语气与排版惯例扩展。
"""
import json
import os
import sys

LANGS = ["zh-CN", "zh-TW", "en", "ja", "ko", "ru", "fr", "es", "de", "pt-BR", "it"]

T = {}

# ── meta / 应用 ────────────────────────────────────────────────────
T["meta.title"] = [
    "PDF 转换器 Web 版", "PDF 轉換器 Web 版", "PDF Converter Web", "PDF コンバーター Web版",
    "PDF 변환기 Web 버전", "PDF Конвертер Web", "Convertisseur PDF Web",
    "Convertidor PDF Web", "PDF-Konverter Web", "Conversor de PDF Web", "Convertitore PDF Web",
]
T["meta.appTitle"] = [
    "PDF 转换器", "PDF 轉換器", "PDF Converter", "PDF コンバーター", "PDF 변환기", "PDF Конвертер",
    "Convertisseur PDF", "Convertidor PDF", "PDF-Konverter", "Conversor de PDF", "Convertitore PDF",
]
T["app.subtitle"] = [
    "Web 版", "Web 版", "Web Edition", "Web エディション", "Web 버전", "Веб-версия",
    "Édition Web", "Edición web", "Web-Edition", "Versão Web", "Edizione Web",
]
T["label.language"] = [
    "语言", "語言", "Language", "言語", "언어", "Язык", "Langue", "Idioma", "Sprache", "Idioma", "Lingua",
]

# ── 按钮 ───────────────────────────────────────────────────────────
T["btn.switchType"] = [
    "切换类型 ▾", "切換類型 ▾", "Switch Type ▾", "種類を切り替え ▾", "형식 전환 ▾", "Сменить тип ▾",
    "Changer de type ▾", "Cambiar tipo ▾", "Typ wechseln ▾", "Trocar tipo ▾", "Cambia tipo ▾",
]
T["btn.installToPhone"] = [
    "📲 安装到手机桌面", "📲 安裝到手機桌面", "📲 Install to Home Screen", "📲 ホーム画面にインストール",
    "📲 홈 화면에 설치", "📲 Установить на экран «Домой»", "📲 Installer sur l'écran d'accueil",
    "📲 Instalar en la pantalla de inicio", "📲 Auf dem Homescreen installieren",
    "📲 Instalar na tela inicial", "📲 Installa sulla schermata Home",
]
T["btn.startConvert"] = [
    "⚡ 开始转换", "⚡ 開始轉換", "⚡ Start Conversion", "⚡ 変換を開始", "⚡ 변환 시작",
    "⚡ Начать преобразование", "⚡ Lancer la conversion", "⚡ Iniciar conversión",
    "⚡ Konvertierung starten", "⚡ Iniciar conversão", "⚡ Avvia conversione",
]
T["btn.clearDone"] = [
    "清空已完成", "清除已完成", "Clear Completed", "完了済みを消去", "완료된 항목 지우기",
    "Очистить завершённые", "Effacer les tâches terminées", "Borrar las completadas",
    "Abgeschlossene entfernen", "Limpar concluídas", "Svuota le completate",
]
T["btn.clearAll"] = [
    "清空全部", "清除全部", "Clear All", "すべて消去", "모두 지우기", "Очистить все",
    "Tout effacer", "Borrar todo", "Alles entfernen", "Limpar todas", "Svuota tutte",
]
T["btn.refresh"] = [
    "刷新", "重新整理", "Refresh", "更新", "새로 고침", "Обновить", "Actualiser", "Actualizar",
    "Aktualisieren", "Atualizar", "Aggiorna",
]
T["btn.clear"] = [
    "清除", "清除", "Clear", "消去", "지우기", "Очистить", "Effacer", "Borrar", "Löschen",
    "Limpar", "Cancella",
]
T["btn.save"] = [
    "保存", "儲存", "Save", "保存", "저장", "Сохранить", "Enregistrer", "Guardar", "Speichern",
    "Salvar", "Salva",
]
T["btn.close"] = [
    "关闭 (Esc)", "關閉 (Esc)", "Close (Esc)", "閉じる (Esc)", "닫기 (Esc)", "Закрыть (Esc)",
    "Fermer (Échap)", "Cerrar (Esc)", "Schließen (Esc)", "Fechar (Esc)", "Chiudi (Esc)",
]

# ── 分区标题 ───────────────────────────────────────────────────────
T["section.queue"] = [
    "任务队列", "工作佇列", "Job Queue", "ジョブキュー", "작업 대기열", "Очередь задач",
    "File de tâches", "Cola de tareas", "Auftragswarteschlange", "Fila de tarefas",
    "Coda di attività",
]
T["section.toolbox"] = [
    "🧰 环境与工具", "🧰 環境與工具", "🧰 Environment & Tools", "🧰 環境とツール", "🧰 환경 및 도구",
    "🧰 Окружение и инструменты", "🧰 Environnement et outils", "🧰 Entorno y herramientas",
    "🧰 Umgebung und Werkzeuge", "🧰 Ambiente e ferramentas", "🧰 Ambiente e strumenti",
]
T["section.parameters"] = [
    "参数", "參數", "Parameters", "パラメータ", "매개변수", "Параметры", "Paramètres", "Parámetros",
    "Parameter", "Parâmetros", "Parametri",
]

# ── 任务队列 ───────────────────────────────────────────────────────
T["queue.empty"] = [
    "暂无任务", "尚無工作", "No jobs", "ジョブがありません", "작업이 없습니다", "Задач нет",
    "Aucune tâche", "No hay tareas", "Keine Aufträge", "Nenhuma tarefa", "Nessuna attività",
]
T["queue.emptyHint"] = [
    "添加文件并点击「开始转换」", "加入檔案並點選「開始轉換」", "Add files and click \"Start Conversion\"",
    "ファイルを追加して「変換を開始」をクリックしてください",
    "파일을 추가한 다음 “변환 시작”을 클릭하세요",
    "Добавьте файлы и нажмите «Начать преобразование»",
    "Ajoutez des fichiers et cliquez sur « Lancer la conversion »",
    "Añade archivos y haz clic en «Iniciar conversión»",
    "Fügen Sie Dateien hinzu und klicken Sie auf „Konvertierung starten“",
    "Adicione arquivos e clique em “Iniciar conversão”",
    "Aggiungi dei file e fai clic su «Avvia conversione»",
]

# ── 拖拽区 ─────────────────────────────────────────────────────────
T["drop.dragHere"] = [
    "拖拽文件到此处", "將檔案拖曳到此處", "Drop files here", "ここにファイルをドロップ",
    "여기에 파일을 끌어다 놓으세요", "Перетащите файлы сюда", "Déposez vos fichiers ici",
    "Arrastra los archivos aquí", "Dateien hierher ziehen", "Arraste os arquivos para cá",
    "Trascina i file qui",
]
T["drop.chooseFile"] = [
    "或点击选择文件", "或點選以選擇檔案", "or click to choose a file",
    "またはクリックしてファイルを選択", "또는 클릭하여 파일 선택",
    "или нажмите, чтобы выбрать файл", "ou cliquez pour choisir un fichier",
    "o haz clic para elegir un archivo", "oder klicken, um eine Datei auszuwählen",
    "ou clique para escolher um arquivo", "oppure fai clic per scegliere un file",
]
T["drop.hintTypes"] = [
    "或点击选择文件（{types}）", "或點選以選擇檔案（{types}）", "or click to choose a file ({types})",
    "またはクリックしてファイルを選択（{types}）", "또는 클릭하여 파일 선택（{types}）",
    "или нажмите, чтобы выбрать файл ({types})", "ou cliquez pour choisir un fichier ({types})",
    "o haz clic para elegir un archivo ({types})",
    "oder klicken, um eine Datei auszuwählen ({types})",
    "ou clique para escolher um arquivo ({types})",
    "oppure fai clic per scegliere un file ({types})",
]
T["drop.hintTypesMulti"] = [
    "或点击选择文件（{types}，可多选）", "或點選以選擇檔案（{types}，可複選）",
    "or click to choose a file ({types}, multiple allowed)",
    "またはクリックしてファイルを選択（{types}、複数可）",
    "또는 클릭하여 파일 선택（{types}, 여러 개 선택 가능）",
    "или нажмите, чтобы выбрать файл ({types}, можно выбрать несколько)",
    "ou cliquez pour choisir un fichier ({types}, sélection multiple possible)",
    "o haz clic para elegir un archivo ({types}, se pueden elegir varios)",
    "oder klicken, um eine Datei auszuwählen ({types}, Mehrfachauswahl möglich)",
    "ou clique para escolher um arquivo ({types}, é possível selecionar vários)",
    "oppure fai clic per scegliere un file ({types}, è possibile selezionarne più di uno)",
]

# ── 提示 ───────────────────────────────────────────────────────────
T["note.downloadHint"] = [
    "转换完成后在右侧任务队列中点击文件名下载。任务与输出文件保存在服务器，移除任务时一并删除。",
    "轉換完成後在工作佇列中點選檔案名稱下載。工作與輸出檔案儲存在伺服器，移除工作時一併刪除。",
    "After conversion, click the file name in the job queue on the right to download it. "
    "Jobs and output files are stored on the server and are deleted when you remove a job.",
    "変換が完了したら、右側のジョブキューでファイル名をクリックしてダウンロードします。"
    "ジョブと出力ファイルはサーバーに保存され、ジョブを削除すると一緒に削除されます。",
    "변환이 끝나면 오른쪽 작업 대기열에서 파일 이름을 클릭해 다운로드하세요. "
    "작업과 출력 파일은 서버에 저장되며 작업을 삭제하면 함께 삭제됩니다.",
    "После преобразования нажмите на имя файла в очереди задач справа, чтобы скачать его. "
    "Задачи и выходные файлы хранятся на сервере и удаляются при удалении задачи.",
    "Une fois la conversion terminée, cliquez sur le nom du fichier dans la file de tâches à droite "
    "pour le télécharger. Les tâches et les fichiers de sortie sont conservés sur le serveur et "
    "supprimés lorsque vous retirez une tâche.",
    "Tras la conversión, haz clic en el nombre del archivo de la cola de tareas de la derecha "
    "para descargarlo. Las tareas y los archivos de salida se guardan en el servidor y se eliminan "
    "al quitar una tarea.",
    "Nach der Konvertierung können Sie die Datei über ihren Namen in der Auftragswarteschlange rechts "
    "herunterladen. Aufträge und Ausgabedateien werden auf dem Server gespeichert und beim Entfernen "
    "eines Auftrags mitgelöscht.",
    "Após a conversão, clique no nome do arquivo na fila de tarefas à direita para baixá-lo. "
    "As tarefas e os arquivos de saída ficam no servidor e são excluídos ao remover uma tarefa.",
    "Dopo la conversione, fai clic sul nome del file nella coda di attività a destra per scaricarlo. "
    "Le attività e i file di output sono conservati sul server e vengono eliminati quando rimuovi "
    "un'attività.",
]

# ── DeepSeek Key 弹窗 ──────────────────────────────────────────────
T["key.title"] = ["DeepSeek API Key"] * 11
# v0.6.3：新增安全提示文案
T["key.securityNote"] = [
    "安全提示：Key 保存在本浏览器的 localStorage 中，提交 AI 任务时会以明文随请求发送给本服务。"
    "请仅在信任的服务器上使用；通过 HTTP（非 HTTPS）访问时 Key 会在网络中明文传输。",
    "安全提示：Key 保存在本瀏覽器的 localStorage 中，提交 AI 工作時會以明文隨請求傳送給本服務。"
    "請僅在信任的伺服器上使用；透過 HTTP（非 HTTPS）存取時 Key 會在網路中明文傳輸。",
    "Security note: the key is kept in this browser's localStorage and sent in clear text with the "
    "request when you submit an AI job. Use it only on servers you trust; over plain HTTP the key "
    "travels unencrypted.",
    "セキュリティ注意：Key はこのブラウザーの localStorage に保存され、AI ジョブ送信時に平文で "
    "リクエストとともに送信されます。信頼できるサーバーでのみ使用してください。HTTP（非 HTTPS）"
    "経由では Key は暗号化されずにネットワークを流れます。",
    "보안 참고: Key는 이 브라우저의 localStorage에 저장되며 AI 작업을 제출할 때 "
    "평문으로 요청과 함께 전송됩니다. 신뢰할 수 있는 서버에서만 사용하세요. "
    "HTTP(비-HTTPS)로 접근하면 Key가 암호화되지 않은 채 네트워크를 통해 전송됩니다.",
    "Примечание по безопасности: ключ хранится в localStorage вашего браузера и отправляется "
    "открытым текстом вместе с запросом при запуске AI-задачи. Используйте только на доверенных "
    "серверах; по HTTP (не HTTPS) ключ передаётся незашифрованным.",
    "Note de sécurité : la clé est conservée dans le localStorage de votre navigateur et envoyée en "
    "clair avec la requête lors d'une tâche d'intelligence artificielle. À n'utiliser que sur des serveurs de confiance ; "
    "en HTTP (non HTTPS), la clé transite non chiffrée.",
    "Nota de seguridad: la clave se guarda en el localStorage de tu navegador y se envía en claro "
    "con la solicitud al enviar un trabajo de inteligencia artificial. Úsala solo en servidores de confianza; por HTTP "
    "(no HTTPS) la clave viaja sin cifrar.",
    "Sicherheitshinweis: Der Schlüssel wird im localStorage deines Browsers gespeichert und beim "
    "Absenden eines AI-Auftrags unverschlüsselt mit der Anfrage gesendet. Nur auf vertrauenswürdigen "
    "Servern verwenden; über HTTP (nicht HTTPS) wird der Schlüssel unverschlüsselt übertragen.",
    "Observação de segurança: a chave fica no localStorage do seu navegador e é enviada em texto "
    "claro com a requisição ao enviar um trabalho de inteligência artificial. Use-a apenas em servidores confiáveis; "
    "via HTTP (não HTTPS) a chave trafega sem criptografia.",
    "Nota di sicurezza: la chiave resta nel localStorage del browser e viene inviata in chiaro "
    "con la richiesta quando invii un job di intelligenza artificiale. Usala solo su server fidati; via HTTP (non HTTPS) "
    "la chiave transita non cifrata.",
]
T["key.needKey"] = [
    "AI 摘要 / 翻译 / 转 Markdown 需要 DeepSeek Key（{link}）。"
    "Key 仅保存在你浏览器的 localStorage，并只在你提交 AI 任务时随请求发送给本服务。",
    "AI 摘要 / 翻譯 / 轉 Markdown 需要 DeepSeek Key（{link}）。"
    "Key 僅儲存在你瀏覽器的 localStorage，並只在你提交 AI 工作時隨請求傳送給本服務。",
    "AI Summary / Translation / Markdown conversion requires a DeepSeek Key ({link}). "
    "The key is stored only in your browser's localStorage and is sent with the request only when "
    "you submit an AI job.",
    "AI 要約・翻訳・Markdown 変換には DeepSeek Key（{link}）が必要です。"
    "Key はブラウザーの localStorage にのみ保存され、AI ジョブを送信するときに限りこのサービスへ送信されます。",
    "AI 요약 / 번역 / Markdown 변환에는 DeepSeek Key({link})가 필요합니다. "
    "Key는 브라우저의 localStorage에만 저장되며 AI 작업을 제출할 때만 이 서비스로 전송됩니다.",
    "Для AI-сводки, перевода и преобразования в Markdown нужен DeepSeek Key ({link}). "
    "Key хранится только в localStorage вашего браузера и отправляется с запросом лишь при запуске AI-задачи.",
    "La synthèse AI / la traduction AI / la conversion Markdown nécessitent une clé DeepSeek ({link}). "
    "La clé est conservée uniquement dans le localStorage de votre navigateur et n'est envoyée avec "
    "la requête que lorsque vous soumettez une tâche AI.",
    "La conversión a resumen / traducción / Markdown con AI requiere una DeepSeek Key ({link}). "
    "La clave se guarda solo en el localStorage de tu navegador y se envía con la solicitud únicamente "
    "cuando envías una tarea de AI.",
    "Die AI-Zusammenfassung / -Übersetzung / -Markdown-Konvertierung benötigt einen DeepSeek Key ({link}). "
    "Der Key wird ausschließlich im localStorage Ihres Browsers gespeichert und nur beim Absenden eines "
    "AI-Auftrags mit der Anfrage gesendet.",
    "O resumo com AI / a tradução / a conversão para Markdown exigem uma DeepSeek Key ({link}). "
    "A chave fica salva apenas no localStorage do seu navegador e só é enviada com a solicitação quando "
    "você envia uma tarefa de AI.",
    "La sintesi con AI / la traduzione / la conversione in Markdown richiedono una DeepSeek Key ({link}). "
    "La chiave viene salvata solo nel localStorage del browser e viene inviata con la richiesta solo "
    "quando invii un'attività AI.",
]
T["key.getKey"] = [
    "获取", "取得", "Get", "取得", "받기", "Получить", "Obtenir", "Obtener", "Abrufen", "Obter",
    "Ottieni",
]

# ── 轻提示 ─────────────────────────────────────────────────────────
T["toast.copied"] = [
    "已复制：{text}", "已複製：{text}", "Copied: {text}", "コピーしました：{text}", "복사됨: {text}",
    "Скопировано: {text}", "Copié : {text}", "Copiado: {text}", "Kopiert: {text}",
    "Copiado: {text}", "Copiato: {text}",
]
T["toast.copyFailed"] = [
    "复制失败，请手动选择文本", "複製失敗，請手動選取文字",
    "Copy failed. Please select the text manually.",
    "コピーに失敗しました。テキストを手動で選択してください。",
    "복사하지 못했습니다. 텍스트를 직접 선택해 주세요.",
    "Не удалось скопировать. Выделите текст вручную.",
    "Échec de la copie, veuillez sélectionner le texte manuellement.",
    "Error al copiar. Selecciona el texto manualmente.",
    "Kopieren fehlgeschlagen. Bitte wählen Sie den Text manuell aus.",
    "Falha ao copiar. Selecione o texto manualmente.",
    "Copia non riuscita. Seleziona il testo manualmente.",
]
T["toast.installed"] = [
    "已安装到桌面", "已安裝到桌面", "Installed to Desktop", "デスクトップにインストールしました",
    "데스크톱에 설치했습니다", "Установлено на рабочий стол", "Installé sur le Bureau",
    "Instalado en el escritorio", "Auf dem Desktop installiert", "Instalado na área de trabalho",
    "Installato sul desktop",
]
T["toast.paramsReset"] = [
    "参数已重置", "參數已重設", "Parameters reset", "パラメータをリセットしました",
    "매개변수를 초기화했습니다", "Параметры сброшены", "Paramètres réinitialisés",
    "Parámetros restablecidos", "Parameter zurückgesetzt", "Parâmetros redefinidos",
    "Parametri reimpostati",
]
T["toast.skippedFiles"] = [
    "已跳过不支持的文件：{files}", "已略過不支援的檔案：{files}", "Skipped unsupported files: {files}",
    "対応していないファイルをスキップしました：{files}", "지원하지 않는 파일을 건너뛰었습니다: {files}",
    "Пропущены неподдерживаемые файлы: {files}", "Fichiers non pris en charge ignorés : {files}",
    "Se omitieron los archivos no admitidos: {files}", "Nicht unterstützte Dateien übersprungen: {files}",
    "Arquivos incompatíveis ignorados: {files}", "File non supportati ignorati: {files}",
]
T["toast.mergeNeeds2"] = [
    "合并 PDF 至少需要 2 个文件", "合併 PDF 至少需要 2 個檔案", "Merging PDFs requires at least 2 files",
    "PDF の結合には少なくとも 2 個のファイルが必要です", "PDF 병합에는 최소 2개의 파일이 필요합니다",
    "Для объединения PDF нужно не менее 2 файлов", "La fusion de PDF nécessite au moins 2 fichiers",
    "Combinar PDF requiere al menos 2 archivos",
    "Das Zusammenführen von PDFs erfordert mindestens 2 Dateien",
    "A mesclagem de PDFs exige pelo menos 2 arquivos", "La fusione di PDF richiede almeno 2 file",
]
T["toast.invalidRange"] = [
    "页码范围无效：起始页大于结束页", "頁碼範圍無效：起始頁大於結束頁",
    "Invalid page range: the start page is greater than the end page",
    "ページ範囲が無効です：開始ページが終了ページより大きしています",
    "잘못된 페이지 범위: 시작 페이지가 끝 페이지보다 큽니다",
    "Недопустимый диапазон страниц: начальная страница больше конечной",
    "Plage de pages invalide : la page de début est supérieure à la page de fin",
    "Intervalo de páginas no válido: la página inicial es mayor que la final",
    "Ungültiger Seitenbereich: Die Startseite liegt nach der Endseite",
    "Intervalo de páginas inválido: a página inicial é maior que a final",
    "Intervallo di pagine non valido: la pagina iniziale è maggiore di quella finale",
]
T["toast.submitFailed"] = [
    "提交失败：{detail}", "提交失敗：{detail}", "Submit failed: {detail}", "送信に失敗しました：{detail}",
    "제출하지 못했습니다: {detail}", "Не удалось отправить: {detail}", "Échec de l'envoi : {detail}",
    "Error al enviar: {detail}", "Übermittlung fehlgeschlagen: {detail}", "Falha no envio: {detail}",
    "Invio non riuscito: {detail}",
]
T["toast.unknownError"] = [
    "未知错误", "未知錯誤", "Unknown error", "不明なエラー", "알 수 없는 오류", "Неизвестная ошибка",
    "Erreur inconnue", "Error desconocido", "Unbekannter Fehler", "Erro desconhecido",
    "Errore sconosciuto",
]
T["toast.queued"] = [
    "已加入任务队列", "已加入工作佇列", "Added to the job queue", "ジョブキューに追加しました",
    "작업 대기열에 추가했습니다", "Добавлено в очередь задач", "Ajouté à la file de tâches",
    "Añadido a la cola de tareas", "Zur Auftragswarteschlange hinzugefügt",
    "Adicionado à fila de tarefas", "Aggiunto alla coda di attività",
]
T["toast.rescanned"] = [
    "已重新扫描环境", "已重新掃描環境", "Environment rescanned", "環境を再スキャンしました",
    "환경을 다시 검사했습니다", "Окружение перепроверено", "Environnement réanalysé",
    "Entorno reexplorado", "Umgebung neu gescannt", "Ambiente verificado novamente",
    "Ambiente ricontrollato",
]
# v0.6.3：下载票据 / 访问令牌相关文案
T["toast.downloadFailed"] = [
    "下载失败：{detail}", "下載失敗：{detail}", "Download failed: {detail}",
    "ダウンロードに失敗しました：{detail}", "다운로드하지 못했습니다: {detail}",
    "Не удалось скачать: {detail}", "Échec du téléchargement : {detail}",
    "Error al descargar: {detail}", "Download fehlgeschlagen: {detail}",
    "Falha no download: {detail}", "Download non riuscito: {detail}",
]
T["token.prompt"] = [
    "本服务器需要访问令牌，请输入：", "本伺服器需要存取權杖，請輸入：",
    "This server requires an access token. Please enter it:",
    "このサーバーにはアクセストークンが必要です。入力してください：",
    "이 서버에는 액세스 토큰이 필요합니다. 입력하세요:",
    "Для этого сервера требуется токен доступа. Введите его:",
    "Ce serveur nécessite un jeton d'accès. Veuillez le saisir :",
    "Este servidor requiere un token de acceso. Introdúcelo:",
    "Dieser Server erfordert ein Zugriffstoken. Bitte eingeben:",
    "Este servidor requer um token de acesso. Insira-o:",
    "Questo server richiede un token di accesso. Inseriscilo:",
]

# ── 任务状态 ───────────────────────────────────────────────────────
T["status.pending"] = [
    "等待", "等待中", "Waiting", "待機中", "대기 중", "Ожидание", "En attente", "En espera",
    "Wartend", "Aguardando", "In attesa",
]
T["status.running"] = [
    "进行中", "進行中", "Running", "実行中", "실행 중", "Выполняется", "En cours", "En curso",
    "In Bearbeitung", "Em execução", "In corso",
]
T["status.completed"] = [
    "完成", "已完成", "Completed", "完了", "완료", "Завершено", "Terminé", "Completado",
    "Abgeschlossen", "Concluída", "Completato",
]
T["status.failed"] = [
    "失败", "失敗", "Failed", "失敗", "실패", "Ошибка", "Échec", "Fallido",
    "Fehlgeschlagen", "Falha", "Non riuscito",
]
T["status.cancelled"] = [
    "已取消", "已取消", "Cancelled", "キャンセル", "취소됨", "Отменено", "Annulé", "Cancelado",
    "Abgebrochen", "Cancelada", "Annullato",
]

# ── 相对时间 ───────────────────────────────────────────────────────
T["time.justNow"] = [
    "刚刚", "剛剛", "just now", "たった今", "방금", "только что", "à l'instant", "ahora mismo",
    "gerade eben", "agora mesmo", "adesso",
]
T["time.minutesAgo"] = [
    "{n} 分钟前", "{n} 分鐘前", "{n} min ago", "{n} 分前", "{n}분 전", "{n} мин назад",
    "il y a {n} min", "hace {n} min", "vor {n} Min.", "há {n} min", "{n} min fa",
]
T["time.hoursAgo"] = [
    "{n} 小时前", "{n} 小時前", "{n} h ago", "{n} 時間前", "{n}시간 전", "{n} ч назад",
    "il y a {n} h", "hace {n} h", "vor {n} Std.", "há {n} h", "{n} ora fa",
]
T["time.daysAgo"] = [
    "{n} 天前", "{n} 天前", "{n} d ago", "{n} 日前", "{n}일 전", "{n} дн. назад",
    "il y a {n} j", "hace {n} d", "vor {n} T.", "há {n} d", "{n} giorni fa",
]

# ── 行内操作 ───────────────────────────────────────────────────────
T["action.remove"] = [
    "移除", "移除", "Remove", "削除", "삭제", "Удалить", "Retirer", "Quitar", "Entfernen",
    "Remover", "Rimuovi",
]
T["action.removeJob"] = [
    "移除任务", "移除工作", "Remove Job", "ジョブを削除", "작업 삭제", "Удалить задачу",
    "Retirer la tâche", "Quitar tarea", "Auftrag entfernen", "Remover tarefa",
    "Rimuovi attività",
]
T["action.retry"] = [
    "↻ 重试", "↻ 重試", "↻ Retry", "↻ 再試行", "↻ 다시 시도", "↻ Повторить", "↻ Réessayer",
    "↻ Reintentar", "↻ Erneut versuchen", "↻ Tentar novamente", "↻ Riprova",
]
T["action.clickToCopy"] = [
    "点击复制", "點選複製", "Click to Copy", "クリックでコピー", "클릭하여 복사",
    "Нажмите, чтобы скопировать", "Cliquez pour copier", "Haz clic para copiar",
    "Zum Kopieren klicken", "Clique para copiar", "Clicca per copiare",
]
T["action.reset"] = [
    "重置", "重設", "Reset", "リセット", "초기화", "Сбросить", "Réinitialiser",
    "Restablecer", "Zurücksetzen", "Redefinir", "Ripristina",
]
T["action.copy"] = [
    "复制", "複製", "Copy", "コピー", "복사", "Копировать", "Copier", "Copiar", "Kopieren",
    "Copiar", "Copiare",
]
T["action.officialSite"] = [
    "官网 ↗", "官網 ↗", "Official Site ↗", "公式サイト ↗", "공식 사이트 ↗", "Официальный сайт ↗",
    "Site officiel ↗", "Sitio oficial ↗", "Offizielle Website ↗", "Site oficial ↗",
    "Sito ufficiale ↗",
]
T["action.configure"] = [
    "点此配置", "點選此處設定", "Configure it here", "ここで設定", "여기서 설정",
    "Настроить здесь", "Configurez-la ici", "Configúrala aquí", "Hier konfigurieren",
    "Configure aqui", "Configura qui",
]

# ── 徽标 ───────────────────────────────────────────────────────────
T["badge.needInstall"] = [
    "需安装", "需安裝", "Install Required", "インストールが必要", "설치 필요", "Требуется установка",
    "Installation requise", "Requiere instalación", "Installation nötig", "Requer instalação",
    "Installazione richiesta",
]
T["badge.needKey"] = [
    "需 Key", "需要 Key", "Key Required", "キーが必要", "키 필요", "Нужен ключ", "Clé requise",
    "Requiere clave", "Schlüssel nötig", "Requer chave", "Chiave richiesta",
]

# ── 工具箱 ─────────────────────────────────────────────────────────
T["tool.available"] = [
    "{ok}/{total} 可用", "{ok}/{total} 可用", "{ok}/{total} available", "{ok}/{total} 利用可能",
    "{ok}/{total} 사용 가능", "доступно {ok}/{total}", "{ok}/{total} disponibles",
    "{ok}/{total} disponibles", "{ok}/{total} verfügbar", "{ok}/{total} disponíveis",
    "{ok}/{total} disponibili",
]
T["label.installed"] = [
    "已安装", "已安裝", "Installed", "インストール済み", "설치됨", "Установлено", "Installé",
    "Instalado", "Installiert", "Instalado", "Installato",
]
T["tool.officialSite"] = [
    "官方网站", "官方網站", "Official Website", "公式サイト", "공식 웹사이트", "Официальный сайт",
    "Site officiel", "Sitio web oficial", "Offizielle Website", "Site oficial", "Sito ufficiale",
]
T["tool.rescan"] = [
    "重新扫描", "重新掃描", "Rescan", "再スキャン", "다시 검사", "Пересканировать", "Réanalyser",
    "Volver a escanear", "Erneut scannen", "Verificar novamente", "Riescana",
]
T["tool.restartNote"] = [
    "安装后重启服务即可自动识别（本地开发：重启 uvicorn；Docker：重新 build）。",
    "安裝後重新啟動服務即可自動辨識（本機開發：重新啟動 uvicorn；Docker：重新 build）。",
    "Restart the service after installing to detect it automatically "
    "(local development: restart uvicorn; Docker: rebuild).",
    "インストール後にサービスを再起動すると自動的に検出されます"
    "（ローカル開発：uvicorn を再起動；Docker：再ビルド）。",
    "설치 후 서비스를 재시작하면 자동으로 인식됩니다"
    "(로컬 개발: uvicorn 재시작; Docker: 다시 빌드).",
    "Перезапустите службу после установки, чтобы инструмент распознавался автоматически "
    "(локальная разработка: перезапустите uvicorn; Docker: пересоберите образ).",
    "Redémarrez le service après l'installation pour le détecter automatiquement "
    "(développement local : redémarrez uvicorn ; Docker : reconstruisez).",
    "Reinicia el servicio tras instalar para que se detecte automáticamente "
    "(desarrollo local: reinicia uvicorn; Docker: reconstruye).",
    "Nach der Installation den Dienst neu starten, damit er automatisch erkannt wird "
    "(lokal: uvicorn neu starten; Docker: neu bauen).",
    "Reinicie o serviço após instalar para que ele seja detectado automaticamente "
    "(desenvolvimento local: reinicie o uvicorn; Docker: reconstrua a imagem).",
    "Riavvia il servizio dopo l'installazione per rilevarlo automaticamente "
    "(sviluppo locale: riavvia uvicorn; Docker: ricostruisci l'immagine).",
]
T["tool.standaloneNote"] = [
    "✅ 已以应用模式运行（桌面图标打开）。", "✅ 已以應用程式模式執行（由桌面圖示開啟）。",
    "✅ Running in app mode (open it from the desktop icon).",
    "✅ アプリモードで実行中です（デスクトップのアイコンから開いてください）。",
    "✅ 앱 모드로 실행 중입니다(데스크톱 아이콘으로 실행하세요).",
    "✅ Запущено в режиме приложения (откройте ярлыком на рабочем столе).",
    "✅ Exécution en mode application (ouvrez-le depuis l'icône du Bureau).",
    "✅ En ejecución en modo aplicación (ábrelo desde el icono del escritorio).",
    "✅ Läuft im App-Modus (über das Desktop-Symbol öffnen).",
    "✅ Executando no modo aplicativo (abra pelo ícone na área de trabalho).",
    "✅ In esecuzione in modalità app (aprite l'icona sul desktop).",
]
T["tool.iosNote"] = [
    "📲 iOS 安装方式：Safari 打开本页 → 分享 → 「添加到主屏幕」。",
    "📲 iOS 安裝方式：以 Safari 開啟本頁 → 分享 →「加入主畫面」。",
    "📲 iOS install: open this page in Safari → Share → \"Add to Home Screen\".",
    "📲 iOS のインストール：Safari でこのページを開く → 共有 →「ホーム画面に追加」。",
    "📲 iOS 설치: Safari에서 이 페이지를 연 뒤 → 공유 → “홈 화면에 추가”.",
    "📲 Установка на iOS: откройте страницу в Safari → Поделиться → На экран «Домой».",
    "📲 Installation sur iOS : ouvrez cette page dans Safari → Partager → « Sur l'écran d'accueil ».",
    "📲 Instalación en iOS: abre esta página en Safari → Compartir → «Añadir a pantalla de inicio».",
    "📲 Installation unter iOS: Diese Seite in Safari öffnen → Teilen → „Zum Homescreen hinzufügen“.",
    "📲 Instalação no iOS: abra esta página no Safari → Compartilhar → “Adicionar à Tela de Início”.",
    "📲 Installazione su iOS: apri questa pagina in Safari → Condividi → «Aggiungi alla schermata Home».",
]
T["tool.androidNote"] = [
    "📲 Android：点侧边栏「安装到手机桌面」，或等 Chrome 弹出安装提示。需 HTTPS 或 localhost 环境。",
    "📲 Android：點選側邊欄「安裝到手機桌面」，或等待 Chrome 顯示安裝提示。需 HTTPS 或 localhost 環境。",
    "📲 Android: tap \"Install to Home Screen\" in the sidebar, or wait for Chrome to show the install "
    "prompt. Requires HTTPS or localhost.",
    "📲 Android：サイドバーの「ホーム画面にインストール」をクリックするか、Chrome のインストール表示を"
    "待ちます。HTTPS または localhost 環境が必要です。",
    "📲 Android: 사이드바의 “홈 화면에 설치”를 누르거나 Chrome의 설치 안내를 기다리세요. "
    "HTTPS 또는 localhost 환경이 필요합니다.",
    "📲 Android: нажмите «Установить на экран „Домой“» на боковой панели или дождитесь запроса "
    "на установку от Chrome. Требуется HTTPS или localhost.",
    "📲 Android : appuyez sur « Installer sur l'écran d'accueil » dans la barre latérale, ou attendez "
    "l'invite d'installation de Chrome. Nécessite HTTPS ou localhost.",
    "📲 Android: pulsa «Instalar en la pantalla de inicio» en la barra lateral o espera al aviso de "
    "instalación de Chrome. Requiere HTTPS o localhost.",
    "📲 Android: Tippen Sie in der Seitenleiste auf „Auf dem Homescreen installieren“ oder warten Sie "
    "auf die Installationsaufforderung von Chrome. Erfordert HTTPS oder localhost.",
    "📲 Android: toque em “Instalar na tela inicial” na barra lateral ou aguarde o aviso de instalação "
    "do Chrome. Requer HTTPS ou localhost.",
    "📲 Android: tocca «Installa sulla schermata Home» nella barra laterale oppure attendi il prompt "
    "di installazione di Chrome. Richiede HTTPS o localhost.",
]

# ── 安装指引（引导条） ─────────────────────────────────────────────
T["guide.toolMissing"] = [
    "此功能需要 {tool}（{cmd}），服务器未安装。安装并重启服务后自动点亮：",
    "此功能需要 {tool}（{cmd}），伺服器尚未安裝。安裝並重新啟動服務後會自動啟用：",
    "This feature requires {tool} ({cmd}), which is not installed on the server. "
    "Install it and restart the service to enable it:",
    "この機能には {tool}（{cmd}）が必要ですが、サーバーにインストールされていません。"
    "インストールしてサービスを再起動すると自動的に有効になります：",
    "이 기능에는 {tool}({cmd})이(가) 필요하지만 서버에 설치되어 있지 않습니다. "
    "설치한 뒤 서비스를 재시작하면 자동으로 활성화됩니다:",
    "Для этой функции нужен {tool} ({cmd}), но он не установлен на сервере. "
    "Установите его и перезапустите службу, чтобы включить:",
    "Cette fonctionnalité nécessite {tool} ({cmd}), qui n'est pas installé sur le serveur. "
    "Installez-le et redémarrez le service pour l'activer :",
    "Esta función requiere {tool} ({cmd}), que no está instalado en el servidor. "
    "Instálalo y reinicia el servicio para activarlo:",
    "Diese Funktion benötigt {tool} ({cmd}), das auf dem Server nicht installiert ist. "
    "Installieren Sie es und starten Sie den Dienst neu, um es zu aktivieren:",
    "Este recurso precisa de {tool} ({cmd}), que não está instalado no servidor. "
    "Instale-o e reinicie o serviço para ativá-lo:",
    "Questa funzione richiede {tool} ({cmd}), che non è installato sul server. "
    "Installalo e riavvia il servizio per attivarla:",
]
T["guide.toolsMissing"] = [
    "部分工具未安装（{tools}），相关功能不可用。展开右下角「{box}」可复制安装命令。",
    "部分工具尚未安裝（{tools}），相關功能無法使用。展開右下角「{box}」可複製安裝指令。",
    "Some tools are not installed ({tools}), so the related features are unavailable. "
    "Expand \"{box}\" at the bottom right to copy the install commands.",
    "一部のツールがインストールされていません（{tools}）。関連する機能は利用できません。"
    "右下の「{box}」を展開するとインストールコマンドをコピーできます。",
    "일부 도구가 설치되어 있지 않습니다({tools}). 관련 기능을 사용할 수 없습니다. "
    "오른쪽 아래 「{box}」를 펼치면 설치 명령을 복사할 수 있습니다.",
    "Некоторые инструменты не установлены ({tools}), поэтому связанные функции недоступны. "
    "Разверните «{box}» справа внизу, чтобы скопировать команды установки.",
    "Certains outils ne sont pas installés ({tools}), les fonctionnalités correspondantes sont "
    "indisponibles. Dépliez « {box} » en bas à droite pour copier les commandes d'installation.",
    "Algunas herramientas no están instaladas ({tools}), por lo que sus funciones no están "
    "disponibles. Expande «{box}» abajo a la derecha para copiar los comandos de instalación.",
    "Einige Tools sind nicht installiert ({tools}), die zugehörigen Funktionen sind daher nicht "
    "verfügbar. Klappen Sie unten rechts „{box}“ auf, um die Installationsbefehle zu kopieren.",
    "Algumas ferramentas não estão instaladas ({tools}), então os recursos relacionados ficam "
    "indisponíveis. Expanda “{box}” no canto inferior direito para copiar os comandos de instalação.",
    "Alcuni strumenti non sono installati ({tools}), quindi le funzioni correlate non sono "
    "disponibili. Espandi «{box}» in basso a destra per copiare i comandi di installazione.",
]
T["guide.needKey"] = [
    "使用此功能需要 DeepSeek API Key，{link}（仅存于浏览器本地）。",
    "使用此功能需要 DeepSeek API Key，{link}（僅儲存在瀏覽器本機）。",
    "This feature requires a DeepSeek API Key. {link} (stored only in your browser).",
    "この機能には DeepSeek API Key が必要です。{link}（ブラウザーにのみ保存されます）。",
    "이 기능에는 DeepSeek API Key가 필요합니다. {link}(브라우저에만 저장됩니다).",
    "Для этой функции нужен DeepSeek API Key. {link} (хранится только в браузере).",
    "Cette fonctionnalité nécessite une clé d'API DeepSeek. {link} (stockée uniquement dans votre "
    "navigateur).",
    "Esta función requiere una DeepSeek API Key. {link} (solo se guarda en tu navegador).",
    "Diese Funktion benötigt einen DeepSeek API Key. {link} (nur lokal im Browser gespeichert).",
    "Este recurso precisa de uma chave de API do DeepSeek. {link} (armazenada apenas no seu navegador).",
    "Questa funzione richiede una chiave API DeepSeek. {link} (conservata solo nel browser).",
]

# ── 参数面板 ───────────────────────────────────────────────────────
T["param.noParams"] = [
    "此类型无需额外参数", "此類型不需要額外參數", "No extra parameters required for this type",
    "このタイプに追加のパラメータは不要です", "이 형식은 추가 매개변수가 필요하지 않습니다",
    "Для этого типа дополнительные параметры не нужны",
    "Aucun paramètre supplémentaire requis pour ce type",
    "Este tipo no requiere parámetros adicionales",
    "Für diesen Typ sind keine zusätzlichen Parameter erforderlich",
    "Este tipo não requer parâmetros adicionais", "Questo tipo non richiede parametri aggiuntivi",
]
T["param.pageFrom"] = [
    "第", "第", "Page", "第", "페이지", "Страница", "Page", "Página", "Seite", "Página", "Pagina",
]
T["param.pageTo"] = [
    "页 —", "頁 —", "—", "ページ —", "쪽 —", "—", "—", "—", "—", "—", "—",
]
T["param.lastPage"] = [
    "末页", "末頁", "Last page", "最終ページ", "마지막 페이지", "последняя страница",
    "Dernière page", "Última página", "Letzte Seite", "Última página", "Ultima pagina",
]
T["param.dpi"] = ["DPI"] * 11
T["param.pageRange"] = [
    "页码范围", "頁碼範圍", "Page Range", "ページ範囲", "페이지 범위", "Диапазон страниц",
    "Plage de pages", "Intervalo de páginas", "Seitenbereich", "Intervalo de páginas",
    "Intervallo di pagine",
]
T["param.jpegQuality"] = [
    "JPEG 质量", "JPEG 品質", "JPEG Quality", "JPEG 品質", "JPEG 품질", "Качество JPEG",
    "Qualité JPEG", "Calidad JPEG", "JPEG-Qualität", "Qualidade JPEG", "Qualità JPEG",
]
T["param.compressionLevel"] = [
    "压缩档位", "壓縮等級", "Compression Level", "圧縮レベル", "압축 수준", "Уровень сжатия",
    "Niveau de compression", "Nivel de compresión", "Komprimierungsstufe", "Nível de compactação",
    "Livello di compressione",
]
T["param.rotationDegrees"] = [
    "旋转角度", "旋轉角度", "Rotation Angle", "回転角度", "회전 각도", "Угол поворота",
    "Angle de rotation", "Ángulo de rotación", "Drehwinkel", "Ângulo de rotação",
    "Angolo di rotazione",
]
T["param.watermarkText"] = [
    "水印文字", "浮水印文字", "Watermark Text", "ウォーターマークの文字", "워터마크 텍스트",
    "Текст водяного знака", "Texte du filigrane", "Texto de la marca de agua",
    "Wasserzeichen-Text", "Texto da marca d'água", "Testo del filigrana",
]
T["param.watermarkFontSize"] = [
    "字号", "字級", "Font Size", "フォントサイズ", "글꼴 크기", "Размер шрифта",
    "Taille de police", "Tamaño de fuente", "Schriftgröße", "Tamanho da fonte",
    "Dimensione del carattere",
]
T["param.password"] = [
    "密码", "密碼", "Password", "パスワード", "비밀번호", "Пароль", "Mot de passe",
    "Contraseña", "Passwort", "Senha", "Password",
]
T["param.ocrLanguages"] = [
    "OCR 语言", "OCR 語言", "OCR Languages", "OCR 言語", "OCR 언어", "Языки OCR",
    "Langues OCR", "Idiomas de OCR", "OCR-Sprachen", "Idiomas do OCR", "Lingue OCR",
]
T["param.aiTargetLanguage"] = [
    "翻译语言", "翻譯語言", "Translation Language", "翻訳先の言語", "번역 언어", "Язык перевода",
    "Langue de traduction", "Idioma de traducción", "Übersetzungssprache", "Idioma de tradução",
    "Lingua di traduzione",
]
T["param.aiMaxInputChars"] = [
    "字符上限", "字元上限", "Character Limit", "文字数上限", "문자 수 제한", "Лимит символов",
    "Limite de caractères", "Límite de caracteres", "Zeichenlimit", "Limite de caracteres",
    "Limite di caratteri",
]
T["param.aiCustomInstruction"] = [
    "附加指令", "附加指令", "Additional Instruction", "追加指示", "추가 지시",
    "Дополнительная инструкция", "Instruction supplémentaire", "Instrucción adicional",
    "Zusätzliche Anweisung", "Instrução adicional", "Istruzione aggiuntiva",
]
T["param.watermarkText.ph"] = [
    "请输入水印文字", "請輸入浮水印文字", "Enter the watermark text",
    "ウォーターマークの文字を入力", "워터마크 텍스트를 입력하세요", "Введите текст водяного знака",
    "Saisissez le texte du filigrane", "Escribe el texto de la marca de agua",
    "Wasserzeichen-Text eingeben", "Digite o texto da marca d'água", "Inserisci il testo del filigrana",
]
T["param.aiCustomInstruction.ph"] = [
    "例如：请用表格呈现", "例如：以表格呈現", "For example: present the result as a table",
    "例：表形式で表示する", "예: 표 형식으로 표시",
    "Например: представьте результат в виде таблицы",
    "Par exemple : présenter le résultat sous forme de tableau",
    "Por ejemplo: presenta el resultado en una tabla",
    "Zum Beispiel: Ergebnis als Tabelle darstellen",
    "Por exemplo: apresente o resultado em uma tabela",
    "Ad esempio: presenta il risultato come tabella",
]

# ── 参数选项 ───────────────────────────────────────────────────────
T["param.compressionLevel.screen"] = [
    "屏幕（最小）", "螢幕（最小）", "Screen (smallest)", "スクリーン（最小）", "화면(최소)",
    "Экран (минимальный)", "Écran (le plus léger)", "Pantalla (el más pequeño)",
    "Bildschirm (kleinste Datei)", "Tela (menor)", "Schermo (minimo)",
]
T["param.compressionLevel.ebook"] = [
    "电子书（推荐）", "電子書（建議）", "Ebook (recommended)", "電子書籍（推奨）", "전자책(권장)",
    "Электронная книга (рекомендуется)", "Ebook (recommandé)", "Ebook (recomendado)",
    "E-Book (empfohlen)", "Ebook (recomendado)", "Ebook (consigliato)",
]
T["param.compressionLevel.printer"] = [
    "打印", "列印", "Print", "印刷", "인쇄", "Печать", "Impression", "Impresión", "Druck",
    "Impressão", "Stampa",
]
T["param.compressionLevel.prepress"] = [
    "印前", "印刷前", "Prepress", "プリプレス", "프리프레스", "Предпечатная подготовка",
    "Prépresse", "Preimpresión", "Druckvorstufe", "Pré-impressão", "Pre-stampa",
]
T["param.compressionLevel.default"] = [
    "默认（接近原质量）", "預設（接近原品質）", "Default (close to the original quality)",
    "デフォルト（元品質に近い）", "기본값(원본 품질에 가까움)",
    "По умолчанию (близко к исходному качеству)",
    "Par défaut (proche de la qualité d'origine)", "Predeterminado (cercano a la calidad original)",
    "Standard (nahe Originalqualität)", "Padrão (próximo da qualidade original)",
    "Predefinito (vicino alla qualità originale)",
]
T["param.ocrLanguages.zhEn"] = [
    "简体+英文", "簡體+英文", "Simplified Chinese + English", "簡体字＋英語", "간체 중국어 + 영어",
    "Китайский (упрощённый) + английский", "Chinois simplifié + anglais",
    "Chino simplificado + inglés", "Vereinfachtes Chinesisch + Englisch",
    "Chinês simplificado + inglês", "Cinese semplificato + inglese",
]
T["param.ocrLanguages.enOnly"] = [
    "纯英文", "純英文", "English only", "英語のみ", "영어만", "Только английский",
    "Anglais uniquement", "Solo inglés", "Nur Englisch", "Somente inglês", "Solo inglese",
]
T["param.ocrLanguages.zhTwEn"] = [
    "繁体+英文", "繁體+英文", "Traditional Chinese + English", "繁体字＋英語", "번체 중국어 + 영어",
    "Китайский (традиционный) + английский", "Chinois traditionnel + anglais",
    "Chino tradicional + inglés", "Traditionelles Chinesisch + Englisch",
    "Chinês tradicional + inglês", "Cinese tradizionale + inglese",
]
T["param.ocrLanguages.jaEn"] = [
    "日文+英文", "日文+英文", "Japanese + English", "日本語＋英語", "일본어 + 영어",
    "Японский + английский", "Japonais + anglais", "Japonés + inglés", "Japanisch + Englisch",
    "Japonês + inglês", "Giapponese + inglese",
]
T["param.aiTargetLanguage.zhHans"] = [
    "简体中文", "簡體中文", "Simplified Chinese", "簡体字中国語", "간체 중국어",
    "Китайский (упрощённый)", "Chinois simplifié", "Chino simplificado",
    "Vereinfachtes Chinesisch", "Chinês simplificado", "Cinese semplificato",
]
T["param.aiTargetLanguage.en"] = [
    "English", "English", "English", "英語", "영어", "Английский", "Anglais", "Inglés",
    "Englisch", "Inglês", "Inglese",
]
T["param.aiTargetLanguage.ja"] = [
    "日本語", "日本語", "Japanese", "日本語", "일본어", "Японский", "Japonais", "Japonés",
    "Japanisch", "Japonês", "Giapponese",
]

# ── 分类（侧边栏） ─────────────────────────────────────────────────
T["cat.pdfToImage"] = [
    "PDF → 图片", "PDF → 圖片", "PDF → Image", "PDF → 画像", "PDF → 이미지", "PDF → изображения",
    "PDF → Image", "PDF → Imagen", "PDF → Bild", "PDF → imagem", "PDF → immagine",
]
T["cat.imageToPDF"] = [
    "图片 → PDF", "圖片 → PDF", "Image → PDF", "画像 → PDF", "이미지 → PDF", "Изображения → PDF",
    "Image → PDF", "Imagen → PDF", "Bild → PDF", "Imagem → PDF", "Immagine → PDF",
]
T["cat.pdfToText"] = [
    "PDF → 文本", "PDF → 文字", "PDF → Text", "PDF → テキスト", "PDF → 텍스트", "PDF → текст",
    "PDF → Texte", "PDF → Texto", "PDF → Text", "PDF → texto", "PDF → testo",
]
T["cat.officeToPDF"] = ["Office → PDF"] * 11
T["cat.pdfToOffice"] = ["PDF → Office"] * 11
T["cat.htmlToPDF"] = [
    "网页", "網頁", "Web Page", "ウェブページ", "웹페이지", "Веб-страница", "Page web",
    "Página web", "Webseite", "Página web", "Pagina web",
]
T["cat.compress"] = [
    "优化", "最佳化", "Optimize", "最適化", "최적화", "Оптимизация", "Optimiser", "Optimizar",
    "Optimieren", "Otimizar", "Ottimizza",
]
T["cat.merge"] = [
    "页面", "頁面", "Pages", "ページ", "페이지", "Страницы", "Pages", "Páginas", "Seiten",
    "Páginas", "Pagine",
]
T["cat.split"] = [
    "页面", "頁面", "Pages", "ページ", "페이지", "Страницы", "Pages", "Páginas", "Seiten",
    "Páginas", "Pagine",
]
T["cat.rotate"] = [
    "编辑", "編輯", "Edit", "編集", "편집", "Редактирование", "Édition", "Editar", "Bearbeiten",
    "Editar", "Modifica",
]
T["cat.watermark"] = [
    "编辑", "編輯", "Edit", "編集", "편집", "Редактирование", "Édition", "Editar", "Bearbeiten",
    "Editar", "Modifica",
]
T["cat.encrypt"] = [
    "安全", "安全性", "Security", "セキュリティ", "보안", "Безопасность", "Sécurité", "Seguridad",
    "Sicherheit", "Segurança", "Sicurezza",
]
T["cat.decrypt"] = [
    "安全", "安全性", "Security", "セキュリティ", "보안", "Безопасность", "Sécurité", "Seguridad",
    "Sicherheit", "Segurança", "Sicurezza",
]
T["cat.ocr"] = ["OCR"] * 11
T["cat.ai"] = ["AI (DeepSeek)"] * 11

# ── 转换类型 ───────────────────────────────────────────────────────
T["type.pdfToPNG"] = ["PDF → PNG"] * 11
T["type.pdfToJPEG"] = ["PDF → JPEG"] * 11
T["type.pdfToTIFF"] = ["PDF → TIFF"] * 11
T["type.pngToPDF"] = ["PNG → PDF"] * 11
T["type.jpegToPDF"] = ["JPEG → PDF"] * 11
T["type.pdfToText"] = T["cat.pdfToText"]
T["type.wordToPDF"] = ["Word → PDF"] * 11
T["type.excelToPDF"] = ["Excel → PDF"] * 11
T["type.pptToPDF"] = ["PPT → PDF"] * 11
T["type.pdfToWord"] = ["PDF → Word"] * 11
T["type.pdfToExcel"] = ["PDF → Excel"] * 11
T["type.htmlToPDF"] = ["HTML → PDF"] * 11
T["type.compressPDF"] = [
    "压缩 PDF", "壓縮 PDF", "Compress PDF", "PDF を圧縮", "PDF 압축", "Сжать PDF",
    "Compresser le PDF", "Comprimir PDF", "PDF komprimieren", "Compactar PDF", "Comprimi PDF",
]
T["type.mergePDF"] = [
    "合并 PDF", "合併 PDF", "Merge PDF", "PDF を結合", "PDF 병합", "Объединить PDF",
    "Fusionner des PDF", "Combinar PDFs", "PDFs zusammenführen", "Mesclar PDF", "Unisci PDF",
]
T["type.splitPDF"] = [
    "拆分 PDF", "拆分 PDF", "Split PDF", "PDF を分割", "PDF 분할", "Разделить PDF",
    "Diviser un PDF", "Dividir PDF", "PDF teilen", "Dividir PDF", "Dividi PDF",
]
T["type.rotatePDF"] = [
    "旋转页面", "旋轉頁面", "Rotate Pages", "ページを回転", "페이지 회전", "Повернуть страницы",
    "Faire pivoter les pages", "Girar páginas", "Seiten drehen", "Girar páginas",
    "Ruota le pagine",
]
T["type.watermarkPDF"] = [
    "添加水印", "加入浮水印", "Add Watermark", "ウォーターマークを追加", "워터마크 추가",
    "Добавить водяной знак", "Ajouter un filigrane", "Añadir marca de agua",
    "Wasserzeichen hinzufügen", "Adicionar marca d'água", "Aggiungi filigrana",
]
T["type.encryptPDF"] = [
    "加密 PDF", "加密 PDF", "Encrypt PDF", "PDF を暗号化", "PDF 암호화", "Зашифровать PDF",
    "Chiffrer le PDF", "Cifrar PDF", "PDF verschlüsseln", "Criptografar PDF", "Cifra PDF",
]
T["type.decryptPDF"] = [
    "解密 PDF", "解密 PDF", "Decrypt PDF", "PDF の暗号化を解除", "PDF 암호화 해제",
    "Расшифровать PDF", "Déchiffrer le PDF", "Descifrar PDF", "PDF entschlüsseln",
    "Descriptografar PDF", "Decifra PDF",
]
T["type.ocrSearchablePDF"] = [
    "OCR 可搜索 PDF", "OCR 可搜尋 PDF", "OCR Searchable PDF", "OCR 検索可能 PDF",
    "OCR 검색 가능 PDF", "PDF с распознанным текстом (OCR)", "PDF recherchable par OCR",
    "PDF con búsqueda por OCR", "Durchsuchbares PDF (OCR)", "PDF pesquisável com OCR",
    "PDF ricercabile con OCR",
]
T["type.pdfAISummary"] = [
    "AI 摘要 (DeepSeek)", "AI 摘要 (DeepSeek)", "AI Summary (DeepSeek)", "AI 要約 (DeepSeek)",
    "AI 요약 (DeepSeek)", "AI-сводка (DeepSeek)", "Résumé AI (DeepSeek)",
    "Resumen con AI (DeepSeek)", "AI-Zusammenfassung (DeepSeek)", "Resumo com AI (DeepSeek)",
    "Riepilogo AI (DeepSeek)",
]
T["type.pdfAITranslate"] = [
    "AI 翻译 (DeepSeek)", "AI 翻譯 (DeepSeek)", "AI Translation (DeepSeek)", "AI 翻訳 (DeepSeek)",
    "AI 번역 (DeepSeek)", "AI-перевод (DeepSeek)", "Traduction AI (DeepSeek)",
    "Traducción con AI (DeepSeek)", "AI-Übersetzung (DeepSeek)", "Tradução com AI (DeepSeek)",
    "Traduzione AI (DeepSeek)",
]
T["type.pdfAIToMarkdown"] = ["AI → Markdown (DeepSeek)"] * 11

# ── 后端原因文案（catalog / type_brief） ───────────────────────────
T["reason.missingTool"] = [
    "缺少工具 {tool}", "缺少工具 {tool}", "Local tool not found: {tool}", "ツールが見つかりません：{tool}",
    "도구를 찾을 수 없습니다: {tool}", "Локальный инструмент не найден: {tool}",
    "Outil local introuvable : {tool}", "No se encontró la herramienta local: {tool}",
    "Lokales Werkzeug nicht gefunden: {tool}", "Ferramenta local não encontrada: {tool}",
    "Strumento locale non trovato: {tool}",
]
T["reason.playwrightMissing"] = [
    "未安装 playwright（pip install playwright && playwright install chromium）",
    "尚未安裝 playwright（pip install playwright && playwright install chromium）",
    "playwright is not installed (pip install playwright && playwright install chromium)",
    "playwright がインストールされていません（pip install playwright && playwright install chromium）",
    "playwright가 설치되어 있지 않습니다(pip install playwright && playwright install chromium)",
    "playwright не установлен (pip install playwright && playwright install chromium)",
    "playwright n'est pas installé (pip install playwright && playwright install chromium)",
    "playwright no está instalado (pip install playwright && playwright install chromium)",
    "playwright ist nicht installiert (pip install playwright && playwright install chromium)",
    "playwright não está instalado (pip install playwright && playwright install chromium)",
    "playwright non è installato (pip install playwright && playwright install chromium)",
]

# ── 其他 ───────────────────────────────────────────────────────────
T["error.noDetails"] = [
    "（无详细信息）", "（無詳細資訊）", "(No further details)", "（詳細情報なし）", "(세부 정보 없음)",
    "(подробностей нет)", "(Aucun détail supplémentaire)", "(Sin más detalles)",
    "(Keine weiteren Details)", "(Sem mais detalhes)", "(Nessun altro dettaglio)",
]
T["list.separator"] = ["、", "、", ", ", "、", ", ", ", ", ", ", ", ", ", ", ", ", ", "]

# ── manifest 语言数据（服务端按 ?lang= 返回） ───────────────────────
MANIFEST = {
    # name 是品牌名，各语言保持 "PDF Converter"；short_name / description / lang 随语言变化
    # zh-CN 的取值与原 manifest.webmanifest 完全一致（不改动既有行为）
    "zh-CN": {
        "name": "PDF Converter",
        "short_name": "PDF转换",
        "description": "PDF ⇄ 图片 / 文本 / Office / HTML / OCR / AI 转换工具",
    },
    "zh-TW": {
        "name": "PDF Converter",
        "short_name": "PDF轉換",
        "description": "PDF ⇄ 圖片 / 文字 / Office / HTML / OCR / AI 轉換工具",
    },
    "en": {
        "name": "PDF Converter",
        "short_name": "PDF Converter",
        "description": "PDF ⇄ image / text / Office / HTML / OCR / AI conversion tool",
    },
    "ja": {
        "name": "PDF Converter",
        "short_name": "PDF変換",
        "description": "PDF ⇄ 画像 / テキスト / Office / HTML / OCR / AI 変換ツール",
    },
    "ko": {
        "name": "PDF Converter",
        "short_name": "PDF변환",
        "description": "PDF ⇄ 이미지 / 텍스트 / Office / HTML / OCR / AI 변환 도구",
    },
    "ru": {
        "name": "PDF Converter",
        "short_name": "PDF Конвертер",
        "description": "PDF ⇄ изображения / текст / Office / HTML / OCR / AI — инструмент конвертации",
    },
    "fr": {
        "name": "PDF Converter",
        "short_name": "PDF Converter",
        "description": "Outil de conversion PDF ⇄ image / texte / Office / HTML / OCR / AI",
    },
    "es": {
        "name": "PDF Converter",
        "short_name": "PDF Converter",
        "description": "Herramienta de conversión PDF ⇄ imagen / texto / Office / HTML / OCR / AI",
    },
    "de": {
        "name": "PDF Converter",
        "short_name": "PDF-Konverter",
        "description": "Werkzeug zur Konvertierung von PDF ⇄ Bild / Text / Office / HTML / OCR / AI",
    },
    "pt-BR": {
        "name": "PDF Converter",
        "short_name": "Conversor PDF",
        "description": "Ferramenta de conversão de PDF ⇄ imagem / texto / Office / HTML / OCR / AI",
    },
    "it": {
        "name": "PDF Converter",
        "short_name": "Convertitore PDF",
        "description": "Strumento di conversione PDF ⇄ immagine / testo / Office / HTML / OCR / AI",
    },
}

# ── 校验并输出 ─────────────────────────────────────────────────────
for k, vals in T.items():
    assert len(vals) == 11, f"{k} 有 {len(vals)} 条译文，应为 11"

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "web", "static", "lang")
os.makedirs(OUT, exist_ok=True)

NATIVE = {
    "zh-CN": "简体中文", "zh-TW": "繁體中文", "en": "English", "ja": "日本語", "ko": "한국어",
    "ru": "Русский", "fr": "Français", "es": "Español", "de": "Deutsch",
    "pt-BR": "Português (Brasil)", "it": "Italiano",
}

# `--check` 只比对不写入，用于确认仓库里的 .js 与本脚本仍然同步
CHECK_ONLY = "--check" in sys.argv

def render(code, index):
    """生成单个语言包的文本内容。"""
    body = {k: v[index] for k, v in T.items()}
    ident = code.replace("-", "_").upper()
    lines = [
        "/* PDF Converter Web —— %s（%s）语言包" % (NATIVE[code], code),
        " *",
        " * 键为语义化英文 key，与 web/static/index.html 的 data-i18n / t() 调用一一对应；",
        " * 译文基线见 docs/TERMINOLOGY.md。由 Scripts 生成，请勿手工调整键顺序。",
        " */",
        "window.WEB_LANG_%s = {" % ident,
    ]
    for k in T:
        lines.append("  %s: %s," % (json.dumps(k, ensure_ascii=False),
                                     json.dumps(body[k], ensure_ascii=False)))
    lines.append("};")
    lines.append("")
    return "\n".join(lines)


drifted = []

for i, code in enumerate(LANGS):
    target = os.path.join(OUT, code + ".js")
    content = render(code, i)
    if CHECK_ONLY:
        # 比对现有文件与生成内容，不一致则记录
        if not os.path.exists(target):
            drifted.append((code, "文件不存在"))
        else:
            cur = open(target, encoding="utf-8").read()
            if cur != content:
                drifted.append((code, "内容与本脚本不一致（可能有人手改过 .js）"))
        continue
    with open(target, "w", encoding="utf-8") as f:
        f.write(content)

if CHECK_ONLY:
    if drifted:
        print("发现 %d 个语言包与本脚本不同步：" % len(drifted))
        for code, why in drifted:
            print("  [FAIL] %s.js —— %s" % (code, why))
        print()
        print("请运行 `python3 Scripts/gen_web_lang.py` 重新生成，或检查是否有误改。")
        sys.exit(1)
    print("全部 %d 个语言包与本脚本同步 ✓" % len(LANGS))
    sys.exit(0)

with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump(MANIFEST, f, ensure_ascii=False, indent=2)
    f.write("\n")

print("语言包已生成：%d keys × %d langs → %s" % (len(T), len(LANGS), OUT))
