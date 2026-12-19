#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""向 Web 版 11 个语言包插入页面管理相关文案（保持各文件 key 顺序一致）。

`Scripts/verify_web_lang.py` 要求 11 个语言包的 key 集合**与顺序**完全一致，
因此新条目必须写入每个文件的同一位置。

用法： python3 Scripts/add_web_localizations.py
"""
import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANG_DIR = os.path.join(REPO_ROOT, "web", "static", "lang")
LANGS = ["zh-CN", "zh-TW", "en", "ja", "ko", "ru", "fr", "es", "de", "pt-BR", "it"]

# key → {语言: 译文}
NEW_ENTRIES = {
    "cat.pageManage": {
        "zh-CN": "页面管理", "zh-TW": "頁面管理", "en": "Page tools",
        "ja": "ページ操作", "ko": "페이지 도구", "ru": "Работа со страницами",
        "fr": "Outils de page", "es": "Gestión de páginas", "de": "Seitenwerkzeuge",
        "pt-BR": "Ferramentas de página", "it": "Strumenti pagina",
    },
    "type.deletePages": {
        "zh-CN": "删除页面", "zh-TW": "刪除頁面", "en": "Delete pages",
        "ja": "ページを削除", "ko": "페이지 삭제", "ru": "Удалить страницы",
        "fr": "Supprimer des pages", "es": "Eliminar páginas", "de": "Seiten löschen",
        "pt-BR": "Excluir páginas", "it": "Elimina pagine",
    },
    "type.extractPages": {
        "zh-CN": "提取页面", "zh-TW": "擷取頁面", "en": "Extract pages",
        "ja": "ページを抽出", "ko": "페이지 추출", "ru": "Извлечь страницы",
        "fr": "Extraire des pages", "es": "Extraer páginas", "de": "Seiten extrahieren",
        "pt-BR": "Extrair páginas", "it": "Estrai pagine",
    },
    "type.reorderPages": {
        "zh-CN": "重排页面", "zh-TW": "重新排列頁面", "en": "Reorder pages",
        "ja": "ページの並べ替え", "ko": "페이지 순서 변경", "ru": "Изменить порядок страниц",
        "fr": "Réordonner les pages", "es": "Reordenar páginas", "de": "Seiten neu anordnen",
        "pt-BR": "Reordenar páginas", "it": "Riordina pagine",
    },
    "param.pageSelection": {
        "zh-CN": "页码", "zh-TW": "頁碼", "en": "Pages",
        "ja": "ページ番号", "ko": "페이지 번호", "ru": "Номера страниц",
        "fr": "Pages", "es": "Páginas", "de": "Seitenzahlen",
        "pt-BR": "Páginas", "it": "Pagine",
    },
    "param.pageOrder": {
        "zh-CN": "页面顺序", "zh-TW": "頁面順序", "en": "Page order",
        "ja": "ページの順序", "ko": "페이지 순서", "ru": "Порядок страниц",
        "fr": "Ordre des pages", "es": "Orden de páginas", "de": "Seitenreihenfolge",
        "pt-BR": "Ordem das páginas", "it": "Ordine delle pagine",
    },
    "param.pageSelection.ph": {
        "zh-CN": "例如 1-3,5", "zh-TW": "例如 1-3,5", "en": "e.g. 1-3,5",
        "ja": "例：1-3,5", "ko": "예: 1-3,5", "ru": "Например, 1-3,5",
        "fr": "ex. 1-3,5", "es": "p. ej. 1-3,5", "de": "z. B. 1-3,5",
        "pt-BR": "ex. 1-3,5", "it": "es. 1-3,5",
    },
    "param.pageOrder.ph": {
        "zh-CN": "例如 5,1,3 表示第 5 页、第 1 页、第 3 页",
        "zh-TW": "例如 5,1,3 表示第 5 頁、第 1 頁、第 3 頁",
        "en": "e.g. 5,1,3 for pages 5, 1, 3",
        "ja": "例：5,1,3 は 5 ページ、1 ページ、3 ページ",
        "ko": "예: 5,1,3 은 5페이지, 1페이지, 3페이지",
        "ru": "Например, 5,1,3 — страницы 5, 1, 3",
        "fr": "ex. 5,1,3 pour les pages 5, 1, 3",
        "es": "p. ej. 5,1,3 para las páginas 5, 1, 3",
        "de": "z. B. 5,1,3 für die Seiten 5, 1, 3",
        "pt-BR": "ex. 5,1,3 para as páginas 5, 1, 3",
        "it": "es. 5,1,3 per le pagine 5, 1, 3",
    },
    "type.redactPDF": {
        "zh-CN": "涂黑脱敏", "zh-TW": "塗黑脫敏", "en": "Redact",
        "ja": "塗りつぶし", "ko": "삭제 처리", "ru": "Удаление данных",
        "fr": "Occultation", "es": "Censurar", "de": "Schwärzen",
        "pt-BR": "Ocultar", "it": "Oscurare",
    },
    "param.redactMode": {
        "zh-CN": "脱敏方式", "zh-TW": "脫敏方式", "en": "Redaction mode",
        "ja": "塗りつぶしモード", "ko": "삭제 모드", "ru": "Режим удаления",
        "fr": "Mode d'occultation", "es": "Modo de censura", "de": "Schwärzungsmodus",
        "pt-BR": "Modo de ocultação", "it": "Modalità di oscuramento",
    },
    "param.redactMode.text": {
        "zh-CN": "按关键词", "zh-TW": "按關鍵字", "en": "By keyword",
        "ja": "キーワードで", "ko": "키워드로", "ru": "По ключевому слову",
        "fr": "Par mot-clé", "es": "Por palabra clave", "de": "Nach Stichwort",
        "pt-BR": "Por palavra-chave", "it": "Per parola chiave",
    },
    "param.redactMode.rects": {
        "zh-CN": "按坐标", "zh-TW": "按座標", "en": "By coordinates",
        "ja": "座標で", "ko": "좌표로", "ru": "По координатам",
        "fr": "Par coordonnées", "es": "Por coordenadas", "de": "Nach Koordinaten",
        "pt-BR": "Por coordenadas", "it": "Per coordinate",
    },
    "param.redactText": {
        "zh-CN": "脱敏关键词", "zh-TW": "脫敏關鍵字", "en": "Keywords",
        "ja": "キーワード", "ko": "키워드", "ru": "Ключевые слова",
        "fr": "Mots-clés", "es": "Palabras clave", "de": "Stichwörter",
        "pt-BR": "Palavras-chave", "it": "Parole chiave",
    },
    "param.redactText.ph": {
        "zh-CN": "例如：身份证号,手机号", "zh-TW": "例如：身分證號,手機號",
        "en": "e.g. ID number, phone", "ja": "例：身分証番号,電話番号",
        "ko": "예: 주민등록번호, 전화번호", "ru": "Например: номер паспорта, телефон",
        "fr": "ex. n° de carte, téléphone", "es": "p. ej. DNI, teléfono",
        "de": "z. B. Ausweisnummer, Telefon", "pt-BR": "ex. CPF, telefone",
        "it": "es. documento, telefono",
    },
    "param.redactRects": {
        "zh-CN": "矩形坐标", "zh-TW": "矩形座標", "en": "Rectangles",
        "ja": "矩形", "ko": "사각형", "ru": "Прямоугольники",
        "fr": "Rectangles", "es": "Rectángulos", "de": "Rechtecke",
        "pt-BR": "Retângulos", "it": "Rettangoli",
    },
    "param.redactRects.ph": {
        "zh-CN": "每行一个 x0,y0,x1,y1", "zh-TW": "每行一個 x0,y0,x1,y1",
        "en": "One x0,y0,x1,y1 per line", "ja": "1 行に 1 つ x0,y0,x1,y1",
        "ko": "한 줄에 하나씩 x0,y0,x1,y1", "ru": "По одному x0,y0,x1,y1 в строке",
        "fr": "Un x0,y0,x1,y1 par ligne", "es": "Uno x0,y0,x1,y1 por línea",
        "de": "Eine Zeile je x0,y0,x1,y1", "pt-BR": "Um por linha",
        "it": "Uno x0,y0,x1,y1 per riga",
    },
    "type.signPDF": {
        "zh-CN": "添加签名", "zh-TW": "新增簽名", "en": "Sign",
        "ja": "署名を追加", "ko": "서명 추가", "ru": "Добавить подпись",
        "fr": "Signer", "es": "Firmar", "de": "Signieren",
        "pt-BR": "Assinar", "it": "Firma",
    },
    "param.signMode": {
        "zh-CN": "签名方式", "zh-TW": "簽名方式", "en": "Signature type",
        "ja": "署名方法", "ko": "서명 방식", "ru": "Тип подписи",
        "fr": "Type de signature", "es": "Tipo de firma", "de": "Signaturart",
        "pt-BR": "Tipo de assinatura", "it": "Tipo di firma",
    },
    "param.signMode.image": {
        "zh-CN": "签名图片", "zh-TW": "簽名圖片", "en": "Signature image",
        "ja": "署名画像", "ko": "서명 이미지", "ru": "Изображение подписи",
        "fr": "Image de signature", "es": "Imagen de firma", "de": "Signaturbild",
        "pt-BBR": "", "pt-BR": "Imagem da assinatura", "it": "Immagine della firma",
    },
    "param.signMode.text": {
        "zh-CN": "文字签名", "zh-TW": "文字簽名", "en": "Text signature",
        "ja": "テキスト署名", "ko": "텍스트 서명", "ru": "Текстовая подпись",
        "fr": "Signature text", "es": "Firma de texto", "de": "Textsignatur",
        "pt-BR": "Assinatura em texto", "it": "Firma testuale",
    },
    "param.signImage": {
        "zh-CN": "签名图片", "zh-TW": "簽名圖片", "en": "Signature image",
        "ja": "署名画像", "ko": "서명 이미지", "ru": "Изображение подписи",
        "fr": "Image de signature", "es": "Imagen de firma", "de": "Signaturbild",
        "pt-BR": "Imagem da assinatura", "it": "Immagine della firma",
    },
    "param.signImage.ph": {
        "zh-CN": "选择图片", "zh-TW": "選擇圖片", "en": "Choose an image",
        "ja": "画像を選択", "ko": "이미지 선택", "ru": "Выберите изображение",
        "fr": "Choisir une image", "es": "Elegir imagen", "de": "Bild auswählen",
        "pt-BR": "Escolher imagem", "it": "Scegli immagine",
    },
    "param.signImage.done": {
        "zh-CN": "已选择", "zh-TW": "已選擇", "en": "Selected",
        "ja": "選択済み", "ko": "선택됨", "ru": "Выбрано",
        "fr": "Sélectionné", "es": "Seleccionada", "de": "Ausgewählt",
        "pt-BR": "Selecionada", "it": "Selezionata",
    },
    "param.signText": {
        "zh-CN": "签名文字", "zh-TW": "簽名文字", "en": "Signature text",
        "ja": "署名テキスト", "ko": "서명 텍스트", "ru": "Текст подписи",
        "fr": "Texte de signature", "es": "Texto de firma", "de": "Signaturtext",
        "pt-BR": "Texto da assinatura", "it": "Testo della firma",
    },
    "param.signText.ph": {
        "zh-CN": "例如：张三", "zh-TW": "例如：張三", "en": "e.g. Jane Doe",
        "ja": "例：山田太郎", "ko": "예: 홍길동", "ru": "Например: Иван Иванов",
        "fr": "ex. Jean Dupont", "es": "p. ej. Juan Pérez", "de": "z. B. Max Mustermann",
        "pt-BR": "ex. João Silva", "it": "es. Mario Rossi",
    },
    "param.signerName": {
        "zh-CN": "签名人", "zh-TW": "簽名人", "en": "Signer",
        "ja": "署名者", "ko": "서명자", "ru": "Подписант",
        "fr": "Signataire", "es": "Firmante", "de": "Unterzeichner",
        "pt-BR": "Signatário", "it": "Firmatario",
    },
    "param.signerName.ph": {
        "zh-CN": "例如：张三", "zh-TW": "例如：張三", "en": "e.g. Jane Doe",
        "ja": "例：山田太郎", "ko": "예: 홍길동", "ru": "Например: Иван Иванов",
        "fr": "ex. Jean Dupont", "es": "p. ej. Juan Pérez", "de": "z. B. Max Mustermann",
        "pt-BR": "ex. João Silva", "it": "es. Mario Rossi",
    },
    "param.signDate": {
        "zh-CN": "签名日期", "zh-TW": "簽名日期", "en": "Date",
        "ja": "日付", "ko": "날짜", "ru": "Дата",
        "fr": "Date", "es": "Fecha", "de": "Datum",
        "pt-BR": "Data", "it": "Data",
    },
    "param.signPage": {
        "zh-CN": "签名页码", "zh-TW": "簽名頁碼", "en": "Page",
        "ja": "ページ", "ko": "페이지", "ru": "Страница",
        "fr": "Page", "es": "Página", "de": "Seite",
        "pt-BR": "Página", "it": "Pagina",
    },
    "param.signPosition": {
        "zh-CN": "签名位置", "zh-TW": "簽名位置", "en": "Position",
        "ja": "位置", "ko": "위치", "ru": "Положение",
        "fr": "Position", "es": "Posición", "de": "Position",
        "pt-BR": "Posição", "it": "Posizione",
    },
    "param.signPosition.br": {
        "zh-CN": "右下", "zh-TW": "右下", "en": "Bottom right",
        "ja": "右下隅", "ko": "오른쪽 아래", "ru": "Справа внизу",
        "fr": "En bas à droite", "es": "Abajo a la derecha", "de": "Unten rechts",
        "pt-BR": "Inferior direito", "it": "In basso a destra",
    },
    "param.signPosition.bl": {
        "zh-CN": "左下", "zh-TW": "左下", "en": "Bottom left",
        "ja": "左下隅", "ko": "왼쪽 아래", "ru": "Слева внизу",
        "fr": "En bas à gauche", "es": "Abajo a la izquierda", "de": "Unten links",
        "pt-BR": "Inferior esquerdo", "it": "In basso a sinistra",
    },
    "param.signPosition.tr": {
        "zh-CN": "右上", "zh-TW": "右上", "en": "Top right",
        "ja": "右上隅", "ko": "오른쪽 위", "ru": "Справа вверху",
        "fr": "En haut à droite", "es": "Arriba a la derecha", "de": "Oben rechts",
        "pt-BR": "Superior direito", "it": "In alto a destra",
    },
    "param.signPosition.tl": {
        "zh-CN": "左上", "zh-TW": "左上", "en": "Top left",
        "ja": "左上隅", "ko": "왼쪽 위", "ru": "Слева вверху",
        "fr": "En haut à gauche", "es": "Arriba a la izquierda", "de": "Oben links",
        "pt-BR": "Superior esquerdo", "it": "In alto a sinistra",
    },
}

# 插入锚点：新条目插到该 key 所在行之后
ANCHORS = {
    "cat.pageManage": '"cat.ai"',
    "type.deletePages": '"type.pdfAIToMarkdown"',
    "type.extractPages": '"type.pdfAIToMarkdown"',
    "type.reorderPages": '"type.pdfAIToMarkdown"',
    "param.pageSelection": '"param.aiCustomInstruction.ph"',
    "param.pageOrder": '"param.aiCustomInstruction.ph"',
    "param.pageSelection.ph": '"param.aiCustomInstruction.ph"',
    "param.pageOrder.ph": '"param.aiCustomInstruction.ph"',
    "type.redactPDF": '"type.reorderPages"',
    "param.redactMode": '"param.aiCustomInstruction.ph"',
    "param.redactMode.text": '"param.aiCustomInstruction.ph"',
    "param.redactMode.rects": '"param.aiCustomInstruction.ph"',
    "param.redactText": '"param.aiCustomInstruction.ph"',
    "param.redactText.ph": '"param.aiCustomInstruction.ph"',
    "param.redactRects": '"param.aiCustomInstruction.ph"',
    "param.redactRects.ph": '"param.aiCustomInstruction.ph"',
    "type.signPDF": '"type.redactPDF"',
    "param.signMode": '"param.redactRects.ph"',
    "param.signMode.image": '"param.redactRects.ph"',
    "param.signMode.text": '"param.redactRects.ph"',
    "param.signImage": '"param.redactRects.ph"',
    "param.signImage.ph": '"param.redactRects.ph"',
    "param.signImage.done": '"param.redactRects.ph"',
    "param.signText": '"param.redactRects.ph"',
    "param.signText.ph": '"param.redactRects.ph"',
    "param.signerName": '"param.redactRects.ph"',
    "param.signerName.ph": '"param.redactRects.ph"',
    "param.signDate": '"param.redactRects.ph"',
    "param.signPage": '"param.redactRects.ph"',
    "param.signPosition": '"param.redactRects.ph"',
    "param.signPosition.br": '"param.redactRects.ph"',
    "param.signPosition.bl": '"param.redactRects.ph"',
    "param.signPosition.tr": '"param.redactRects.ph"',
    "param.signPosition.tl": '"param.redactRects.ph"',
}

# 同一锚点内的条目顺序（保证各语言包顺序一致）
ORDER = ["cat.pageManage", "type.deletePages", "type.extractPages", "type.reorderPages",
         "type.redactPDF",
         "param.pageSelection", "param.pageOrder", "param.pageSelection.ph", "param.pageOrder.ph",
         "param.redactMode", "param.redactMode.text", "param.redactMode.rects",
         "param.redactText", "param.redactText.ph",
         "param.redactRects", "param.redactRects.ph",
         "type.signPDF",
         "param.signMode", "param.signMode.image", "param.signMode.text",
         "param.signImage", "param.signImage.ph", "param.signImage.done",
         "param.signText", "param.signText.ph",
         "param.signerName", "param.signerName.ph",
         "param.signDate", "param.signPage", "param.signPosition",
         "param.signPosition.br", "param.signPosition.bl",
         "param.signPosition.tr", "param.signPosition.tl"]


def escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def main() -> int:
    for locale in LANGS:
        path = os.path.join(LANG_DIR, f"{locale}.js")
        if not os.path.isfile(path):
            print(f"缺少语言包 {locale}.js", file=sys.stderr)
            return 1
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()

        existing = set(re.findall(r'^\s*"([^"]+)":', "\n".join(lines), re.M))
        if all(k in existing for k in ORDER):
            print(f"{locale}: 已包含全部新条目，跳过")
            continue

        # 按锚点分组，保持组内 ORDER 的相对次序
        by_anchor: dict[str, list[str]] = {}
        for key in ORDER:
            by_anchor.setdefault(ANCHORS[key], []).append(key)

        out: list[str] = []
        done_anchors: set[str] = set()
        for line in lines:
            out.append(line)
            stripped = line.strip()
            for anchor, keys in by_anchor.items():
                if anchor in done_anchors or not stripped.startswith(anchor):
                    continue
                done_anchors.add(anchor)
                for key in keys:
                    if key in existing:
                        continue
                    value = escape(NEW_ENTRIES[key][locale])
                    out.append(f'  "{key}": "{value}",')

        missing_anchors = set(by_anchor) - done_anchors
        if missing_anchors:
            print(f"{locale}: 找不到锚点 {missing_anchors}", file=sys.stderr)
            return 1

        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(out) + "\n")
        print(f"{locale}: 已插入 {len(ORDER)} 条")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
