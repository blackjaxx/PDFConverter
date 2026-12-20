#!/usr/bin/env bash
#
# PDFConverter —— 本地化资产一致性总校验
#
# 依次串行运行十二个独立校验脚本。各脚本的判定口径不同
# （门面页无占位符但有结构符号与硬 token，Web 版有 {n} 插值且 token 集合不同，
# 产物后缀与输入扩展名需跨 Swift/Python 两种语言比对，App 层 import 需跨模块边界判定），
# 因此**不合并规则**，只做统一入口。
#
# 用法：
#   Scripts/verify_all.sh              # 校验全部
#   Scripts/verify_all.sh --quiet      # 只输出汇总
#
# 退出码 0 表示全部通过，非 0 表示有失败项。

set -uo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT" || exit 2

QUIET=0
[[ "${1:-}" == "--quiet" ]] && QUIET=1

# 名称 → 脚本路径 → 它覆盖的资产
CHECKS=(
  "桌面端语言包|Scripts/verify_strings.py|PDFConverter/Resources/*.lproj（11 语种 × 125 key）"
  "门面页语言包|Scripts/verify_lang_js.py|lang/*.js + 11 个 README（11 语种 × 111 key）"
  "Web 版语言包|Scripts/verify_web_lang.py|web/static/lang/*.js（11 语种 × 139 key）"
  "产物布局|Scripts/verify_lproj_layout.py|project.pbxproj 的 .lproj 拷贝布局"
  "产物后缀|Scripts/verify_output_suffix.py|桌面端 ConversionType.outputSuffix ↔ Web 端 OUTPUT_SUFFIX"
  "输入扩展名|Scripts/verify_type_accept.py|桌面端 ConversionType.acceptedExtensions ↔ Web 端 accept"
  "界面覆盖|Scripts/verify_ui_coverage.py|参数面板是否覆盖全部 ConversionCategory"
  "工程登记|Scripts/verify_pbxproj_sources.py|App 层 Swift 文件是否都登记进了 Xcode 项目"
  "视图引用|Scripts/verify_viewmodel_refs.py|视图里 viewModel.xxx 引用是否都真实存在"
  "模块导入|Scripts/verify_app_imports.py|App 层文件是否正确 import PDFConverterCore"
  "版本号|Scripts/verify_version.py|Info.plist / pbxproj / CoreInfo 三处版本是否一致"
  "未发布版本号|Scripts/verify_no_stale_versions.py|源码注释里是否引用了尚未发布的版本号"
)

failed=0
declare -a RESULTS

for entry in "${CHECKS[@]}"; do
  IFS='|' read -r name script scope <<< "$entry"

  if [[ ! -f "$script" ]]; then
    RESULTS+=("SKIP  $name（$script 不存在）")
    failed=1
    continue
  fi

  output="$(python3 "$script" 2>&1)"
  code=$?

  if [[ $code -eq 0 ]]; then
    RESULTS+=("PASS  $name")
    [[ $QUIET -eq 0 ]] && echo "$output"
  else
    failed=1
    RESULTS+=("FAIL  $name")
    echo "$output"
  fi
done

echo
echo "═══════ 资产一致性校验汇总 ═══════"
for r in "${RESULTS[@]}"; do
  echo "  $r"
done
echo
if [[ $failed -eq 0 ]]; then
  echo "全部通过 ✓"
  exit 0
else
  echo "存在失败项 ✗"
  exit 1
fi
