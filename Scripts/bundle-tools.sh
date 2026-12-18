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

# ── 干净机器检查 ────────────────────────────────────────────────
#
# 上面那步「工具能不能启动」在 CI 上是**假阳性**：CI 刚 brew install 过，
# /opt/homebrew/... 这些路径真实存在，所以 dylib 里的绝对路径引用照样能加载。
# 真实用户机器上没有 Homebrew，一启动就 Library not loaded。
#
# 所以这里查的是**引用字符串本身**：任何指向非系统路径的 dylib 依赖，
# 都意味着换台机器就跑不起来 —— 这类问题必须在打包阶段拦下。
echo ""
echo "=== Checking for external dylib references ==="
EXTERNAL_FOUND=0
while IFS= read -r -d '' lib; do
  # LC_LOAD_DYLIB 的 name 字段就是引用路径（otool -L 显示的是 install_name，
  # 不是引用路径，所以不能用它）
  refs=$(otool -l "$lib" 2>/dev/null | awk '
    /cmd LC_LOAD_DYLIB/ { inload=1; next }
    inload && /^ *name /{ print $2; inload=0 }
    /^ *cmd /{ if (inload) inload=0 }
  ')
  while read -r ref; do
    [ -z "$ref" ] && continue
    case "$ref" in
      /*)  # 绝对路径：只有系统目录是安全的
        case "$ref" in
          /usr/lib/*|/usr/libexec/*|/System/Library/*|/System/iOSSupport/*) ;;
          *) echo "    ✗ $(basename "$lib") → $ref"; EXTERNAL_FOUND=1 ;;
        esac
        ;;
    esac
  done <<< "$refs"
done < <(find "$DEST" -type f -name "*.dylib" -print0)

if [[ $EXTERNAL_FOUND -eq 1 ]]; then
  echo ""
  echo "=== External dylib references found ==="
  echo "这些引用指向 Homebrew 等外部路径，在没有安装 Homebrew 的用户机器上"
  echo "会导致 'Library not loaded'。必须全部改写为 @loader_path/。"
  exit 1
fi
echo "  ✅ No external dylib references — tools are self-contained."

echo ""
echo "✅ Done."
