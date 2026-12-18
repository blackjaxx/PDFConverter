#!/usr/bin/env bash
# Copies Homebrew-built CLI tools AND their dylib dependencies into Resources/tools
# for fully offline distribution.
#
# v0.4.8 重写：原 bash 版本 edge cases 太多（@rpath/@executable_path 解析、
# bash 3/4 兼容、set -e + cp identical 失败等），改用 Python 实现核心 bundling。
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/Resources/tools"
mkdir -p "$DEST"

# --- main -------------------------------------------------------------------

echo "Bundling tools into $DEST"
python3 "$(dirname "$0")/bundle_tools.py" --dest "$DEST"

# --- tessdata ---------------------------------------------------------------

if command -v brew &>/dev/null; then
  TESSDATA_SRC="$(brew --prefix tesseract 2>/dev/null)/share/tessdata" || true
  if [[ -d "$TESSDATA_SRC" ]]; then
    mkdir -p "$DEST/tesseract/tessdata"
    cp -R "$TESSDATA_SRC/"* "$DEST/tesseract/tessdata/" 2>/dev/null || true
    echo "✓ tessdata copied"
  fi
fi

# --- ad-hoc codesign -------------------------------------------------------

# 给所有 bundle 进来的工具加 ad-hoc 签名（macOS 14+ 强制要求 dylib 链接签名一致）
echo ""
echo "=== Ad-hoc signing ==="
for d in "$DEST/poppler" "$DEST/qpdf" "$DEST/ghostscript" "$DEST/tesseract"; do
  if [[ -d "$d" ]]; then
    # 先签名 dylib（自底向上顺序很重要）
    while IFS= read -r -d "" lib; do
      codesign --force --sign - "$lib" 2>/dev/null || true
    done < <(find "$d" -type f -name "*.dylib" -print0 | sort -z)

    # 最后签名主二进制
    for bin in "$d"/*; do
      if [[ -x "$bin" ]] && [[ ! "$bin" == *.dylib ]]; then
        codesign --force --sign - "$bin" 2>/dev/null || true
      fi
    done
  fi
done
echo "✓ signing done"

# --- summary ----------------------------------------------------------------

echo ""
echo "=== Bundled tree ==="
find "$DEST" -type f | sort | while read -r f; do
  size=$(du -h "$f" | cut -f1)
  echo "  $size  ${f#$ROOT/}"
done

# --- verification -----------------------------------------------------------

echo ""
echo "=== Verification ==="
FAILED=0
for tool_path in \
    "$DEST/poppler/pdftoppm" \
    "$DEST/poppler/pdftotext" \
    "$DEST/qpdf/qpdf" \
    "$DEST/ghostscript/gs" \
    "$DEST/tesseract/tesseract"; do
  name=$(basename "$tool_path")
  printf "  %-12s ... " "$name"
  if "$tool_path" --version >/dev/null 2>&1 || \
     "$tool_path" -version >/dev/null 2>&1 || \
     "$tool_path" version >/dev/null 2>&1 || \
     "$tool_path" -h >/dev/null 2>&1; then
    echo "OK"
  else
    echo "FAIL"
    # 诊断信息要完整：之前只 grep "@rpath|@executable"，
    # 依赖已被改写成 @loader_path 时就什么都看不到，只能看到「工具失败」，
    # 无从判断是缺库还是签名问题。
    # 注意每条诊断命令都带 `|| true` —— 否则 grep 无匹配返回 1，
    # 在 set -e 下会让脚本直接退出，后面的工具根本没被验证。
    echo "      --- otool -L ---"
    otool -L "$tool_path" 2>&1 | sed "s/^/      /" || true
    echo "      --- runtime error ---"
    "$tool_path" --version 2>&1 | head -8 | sed "s/^/      /" || true
    echo "      --- codesign ---"
    codesign -dv "$tool_path" 2>&1 | head -6 | sed "s/^/      /" || true
    FAILED=1
  fi
done

if [[ $FAILED -eq 1 ]]; then
  echo ""
  echo "=== One or more tools FAILED verification ==="
  # v0.6.0：此前这里只打印警告就继续，最后还无条件输出 "✅ Done."——
  # 工具根本跑不起来也照样打包发版，用户拿到手才发现 PDF 转图片、OCR 全废。
  # 现在真正失败即中断，让问题在打包阶段就暴露。
  exit 1
fi
echo ""
echo "✅ Done."
