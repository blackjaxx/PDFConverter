#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""向 11 个桌面端 .lproj 语言包批量插入新文案（保持各文件 key 顺序一致）。

`Scripts/verify_strings.py` 要求所有语言包的 key 集合**与顺序**都与源文件
（zh-Hans）完全一致，因此新增文案必须写入到每个文件的同一个位置。
本脚本把新条目插到锚点行之后，并保证插入顺序在所有语言包中一致。

用法： python3 Scripts/add_localizations.py
"""
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(REPO_ROOT, "PDFConverter", "Resources")
LOCALES = ["zh-Hans", "zh-Hant", "en", "ja", "ko", "ru", "fr", "es", "de", "pt-BR", "it"]

# 新增条目的 key 顺序（所有语言包一致）
TYPE_ENTRIES = ["type.pageManage", "type.deletePages", "type.extractPages", "type.reorderPages"]
PARAM_ENTRIES = [
    "param.dpi", "param.compressionLevel", "param.rotationDegrees", "param.watermarkText",
    "param.password", "param.ocrLanguages", "param.aiTargetLanguage", "param.aiMaxInputChars",
    "param.aiCustomInstruction", "param.pageSelection", "param.pageOrder",
]
OPTION_ENTRIES = ["options.pageManageHint"]
SIDEBAR_ENTRIES = ["sidebar.title", "badge.preview", "badge.needInstall"]

# 侧边栏与徽章文案：单独成表，便于按 key 维度维护
SIDEBAR_TRANSLATIONS = {
    "sidebar.title": {
        "zh-Hans": "转换类型", "zh-Hant": "轉換類型", "en": "Conversion types",
        "ja": "変換タイプ", "ko": "변환 유형", "ru": "Типы преобразований",
        "fr": "Types de conversion", "es": "Tipos de conversión",
        "de": "Konvertierungstypen", "pt-BR": "Tipos de conversão",
        "it": "Tipi di conversione",
    },
    "badge.preview": {
        "zh-Hans": "预览", "zh-Hant": "預覽", "en": "Preview",
        "ja": "プレビュー", "ko": "미리보기", "ru": "Предпросмотр",
        "fr": "Aperçu", "es": "Vista previa", "de": "Vorschau",
        "pt-BR": "Pré-visualização", "it": "Anteprima",
    },
    "badge.needInstall": {
        "zh-Hans": "需安装", "zh-Hant": "需安裝", "en": "Setup needed",
        "ja": "セットアップが必要", "ko": "설치 필요", "ru": "Нужна установка",
        "fr": "Installation requise", "es": "Requiere instalación",
        "de": "Installation nötig", "pt-BR": "Requer instalação",
        "it": "Richiede installazione",
    },
}

TRANSLATIONS = {
    "zh-Hans": {
        "type.pageManage": "页面管理",
        "type.deletePages": "删除页面",
        "type.extractPages": "提取页面",
        "type.reorderPages": "重排页面",
        "param.dpi": "DPI",
        "param.compressionLevel": "压缩档位",
        "param.rotationDegrees": "旋转角度",
        "param.watermarkText": "水印文字",
        "param.password": "密码",
        "param.ocrLanguages": "OCR 语言",
        "param.aiTargetLanguage": "翻译语言",
        "param.aiMaxInputChars": "字符上限",
        "param.aiCustomInstruction": "附加指令",
        "param.pageSelection": "页码",
        "param.pageOrder": "页面顺序",
        "options.pageManageHint": "例如 1-3,5 表示第 1 至 3 页和第 5 页",
    },
    "zh-Hant": {
        "type.pageManage": "頁面管理",
        "type.deletePages": "刪除頁面",
        "type.extractPages": "擷取頁面",
        "type.reorderPages": "重新排列頁面",
        "param.dpi": "DPI",
        "param.compressionLevel": "壓縮等級",
        "param.rotationDegrees": "旋轉角度",
        "param.watermarkText": "浮水印文字",
        "param.password": "密碼",
        "param.ocrLanguages": "OCR 語言",
        "param.aiTargetLanguage": "翻譯語言",
        "param.aiMaxInputChars": "字元上限",
        "param.aiCustomInstruction": "附加指令",
        "param.pageSelection": "頁碼",
        "param.pageOrder": "頁面順序",
        "options.pageManageHint": "例如 1-3,5 表示第 1 至 3 頁和第 5 頁",
    },
    "en": {
        "type.pageManage": "Page tools",
        "type.deletePages": "Delete pages",
        "type.extractPages": "Extract pages",
        "type.reorderPages": "Reorder pages",
        "param.dpi": "DPI",
        "param.compressionLevel": "Compression level",
        "param.rotationDegrees": "Rotation",
        "param.watermarkText": "Watermark text",
        "param.password": "Password",
        "param.ocrLanguages": "OCR languages",
        "param.aiTargetLanguage": "Target language",
        "param.aiMaxInputChars": "Max characters",
        "param.aiCustomInstruction": "Extra instruction",
        "param.pageSelection": "Pages",
        "param.pageOrder": "Page order",
        "options.pageManageHint": "For example, 1-3,5 means pages 1 to 3 and page 5",
    },
    "ja": {
        "type.pageManage": "ページ操作",
        "type.deletePages": "ページを削除",
        "type.extractPages": "ページを抽出",
        "type.reorderPages": "ページの並べ替え",
        "param.dpi": "DPI",
        "param.compressionLevel": "圧縮レベル",
        "param.rotationDegrees": "回転角度",
        "param.watermarkText": "透かし文字",
        "param.password": "パスワード",
        "param.ocrLanguages": "OCR 言語",
        "param.aiTargetLanguage": "翻訳先の言語",
        "param.aiMaxInputChars": "最大文字数",
        "param.aiCustomInstruction": "追加指示",
        "param.pageSelection": "ページ番号",
        "param.pageOrder": "ページの順序",
        "options.pageManageHint": "例：1-3,5 は 1〜3 ページと 5 ページを意味します",
    },
    "ko": {
        "type.pageManage": "페이지 도구",
        "type.deletePages": "페이지 삭제",
        "type.extractPages": "페이지 추출",
        "type.reorderPages": "페이지 순서 변경",
        "param.dpi": "DPI",
        "param.compressionLevel": "압축 수준",
        "param.rotationDegrees": "회전 각도",
        "param.watermarkText": "워터마크 텍스트",
        "param.password": "비밀번호",
        "param.ocrLanguages": "OCR 언어",
        "param.aiTargetLanguage": "번역 언어",
        "param.aiMaxInputChars": "최대 문자 수",
        "param.aiCustomInstruction": "추가 지시",
        "param.pageSelection": "페이지 번호",
        "param.pageOrder": "페이지 순서",
        "options.pageManageHint": "예: 1-3,5 는 1~3 페이지와 5 페이지를 뜻합니다",
    },
    "ru": {
        "type.pageManage": "Работа со страницами",
        "type.deletePages": "Удалить страницы",
        "type.extractPages": "Извлечь страницы",
        "type.reorderPages": "Изменить порядок страниц",
        "param.dpi": "DPI",
        "param.compressionLevel": "Уровень сжатия",
        "param.rotationDegrees": "Угол поворота",
        "param.watermarkText": "Текст водяного знака",
        "param.password": "Пароль",
        "param.ocrLanguages": "Языки OCR",
        "param.aiTargetLanguage": "Язык перевода",
        "param.aiMaxInputChars": "Макс. символов",
        "param.aiCustomInstruction": "Доп. указание",
        "param.pageSelection": "Номера страниц",
        "param.pageOrder": "Порядок страниц",
        "options.pageManageHint": "Например, 1-3,5 — страницы с 1 по 3 и страница 5",
    },
    "fr": {
        "type.pageManage": "Outils de page",
        "type.deletePages": "Supprimer des pages",
        "type.extractPages": "Extraire des pages",
        "type.reorderPages": "Réordonner les pages",
        "param.dpi": "DPI",
        "param.compressionLevel": "Niveau de compression",
        "param.rotationDegrees": "Angle de rotation",
        "param.watermarkText": "Texte du filigrane",
        "param.password": "Mot de passe",
        "param.ocrLanguages": "Langues OCR",
        "param.aiTargetLanguage": "Langue cible",
        "param.aiMaxInputChars": "Caractères max",
        "param.aiCustomInstruction": "Instruction supplémentaire",
        "param.pageSelection": "Pages",
        "param.pageOrder": "Ordre des pages",
        "options.pageManageHint": "Par exemple, 1-3,5 signifie les pages 1 à 3 et la page 5",
    },
    "es": {
        "type.pageManage": "Gestión de páginas",
        "type.deletePages": "Eliminar páginas",
        "type.extractPages": "Extraer páginas",
        "type.reorderPages": "Reordenar páginas",
        "param.dpi": "DPI",
        "param.compressionLevel": "Nivel de compresión",
        "param.rotationDegrees": "Ángulo de rotación",
        "param.watermarkText": "Texto de marca de agua",
        "param.password": "Contraseña",
        "param.ocrLanguages": "Idiomas de OCR",
        "param.aiTargetLanguage": "Idioma de destino",
        "param.aiMaxInputChars": "Máx. caracteres",
        "param.aiCustomInstruction": "Instrucción adicional",
        "param.pageSelection": "Páginas",
        "param.pageOrder": "Orden de páginas",
        "options.pageManageHint": "Por ejemplo, 1-3,5 significa las páginas 1 a 3 y la página 5",
    },
    "de": {
        "type.pageManage": "Seitenwerkzeuge",
        "type.deletePages": "Seiten löschen",
        "type.extractPages": "Seiten extrahieren",
        "type.reorderPages": "Seiten neu anordnen",
        "param.dpi": "DPI",
        "param.compressionLevel": "Komprimierungsstufe",
        "param.rotationDegrees": "Drehwinkel",
        "param.watermarkText": "Wasserzeichen-Text",
        "param.password": "Passwort",
        "param.ocrLanguages": "OCR-Sprachen",
        "param.aiTargetLanguage": "Zielsprache",
        "param.aiMaxInputChars": "Max. Zeichen",
        "param.aiCustomInstruction": "Zusatzanweisung",
        "param.pageSelection": "Seitenzahlen",
        "param.pageOrder": "Seitenreihenfolge",
        "options.pageManageHint": "Beispiel: 1-3,5 bedeutet Seiten 1 bis 3 und Seite 5",
    },
    "pt-BR": {
        "type.pageManage": "Ferramentas de página",
        "type.deletePages": "Excluir páginas",
        "type.extractPages": "Extrair páginas",
        "type.reorderPages": "Reordenar páginas",
        "param.dpi": "DPI",
        "param.compressionLevel": "Nível de compressão",
        "param.rotationDegrees": "Ângulo de rotação",
        "param.watermarkText": "Texto da marca d'água",
        "param.password": "Senha",
        "param.ocrLanguages": "Idiomas de OCR",
        "param.aiTargetLanguage": "Idioma de destino",
        "param.aiMaxInputChars": "Máx. caracteres",
        "param.aiCustomInstruction": "Instrução adicional",
        "param.pageSelection": "Páginas",
        "param.pageOrder": "Ordem das páginas",
        "options.pageManageHint": "Por exemplo, 1-3,5 significa as páginas 1 a 3 e a página 5",
    },
    "it": {
        "type.pageManage": "Strumenti pagina",
        "type.deletePages": "Elimina pagine",
        "type.extractPages": "Estrai pagine",
        "type.reorderPages": "Riordina pagine",
        "param.dpi": "DPI",
        "param.compressionLevel": "Livello di compressione",
        "param.rotationDegrees": "Angolo di rotazione",
        "param.watermarkText": "Testo della filigrana",
        "param.password": "Password",
        "param.ocrLanguages": "Lingue OCR",
        "param.aiTargetLanguage": "Lingua di destinazione",
        "param.aiMaxInputChars": "Caratteri max",
        "param.aiCustomInstruction": "Istruzione aggiuntiva",
        "param.pageSelection": "Pagine",
        "param.pageOrder": "Ordine delle pagine",
        "options.pageManageHint": "Ad esempio, 1-3,5 indica le pagine da 1 a 3 e la pagina 5",
    },
}

TYPE_ANCHOR = '"type.pdfAIToMarkdown"'


def escape(value: str) -> str:
    """转义 .strings 文件里的双引号与反斜杠。"""
    return value.replace("\\", "\\\\").replace('"', '\\"')


def main() -> int:
    all_keys = TYPE_ENTRIES + PARAM_ENTRIES + OPTION_ENTRIES + SIDEBAR_ENTRIES
    for locale in LOCALES:
        table = dict(TRANSLATIONS[locale])
        for key, per_locale in SIDEBAR_TRANSLATIONS.items():
            table[key] = per_locale[locale]
        missing = [k for k in all_keys if k not in table]
        if missing:
            print(f"{locale}: 缺少译文 {missing}", file=sys.stderr)
            return 1

        path = os.path.join(BASE, f"{locale}.lproj", "Localizable.strings")
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()

        existing = set()
        for line in lines:
            if line.startswith('"'):
                existing.add(line.split('"', 2)[1])

        # 已经在文件里（重复执行脚本）→ 跳过，避免重复插入
        if all(k in existing for k in all_keys):
            print(f"{locale}: 已包含全部新条目，跳过")
            continue

        # 1) type.* 插到锚点行之后
        out = []
        inserted_types = False
        for line in lines:
            out.append(line)
            if not inserted_types and line.startswith(TYPE_ANCHOR):
                for key in TYPE_ENTRIES:
                    if key in existing:
                        continue
                    out.append(f'"{key}" = "{escape(table[key])}";')
                inserted_types = True
        if not inserted_types:
            print(f"{locale}: 找不到锚点 {TYPE_ANCHOR}", file=sys.stderr)
            return 1

        # 2) param.* 与 options.* 追加到文件末尾
        for key in PARAM_ENTRIES + OPTION_ENTRIES + SIDEBAR_ENTRIES:
            if key in existing:
                continue
            out.append(f'"{key}" = "{escape(table[key])}";')

        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(out) + "\n")
        print(f"{locale}: 已插入 {len(all_keys)} 条")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
