"""页码选择语法解析（Web 版）—— 与桌面版 `PageSelectionParser` 语义一致。

页码选择语法：
    "1-3,5,8-10"   →  [1, 2, 3, 5, 8, 9, 10]
    "5"            →  [5]
    "2-4, 4-6"     →  [2, 3, 4, 5, 6]   （区间重叠自动合并，重复页码自动去重）

约定：
- 页码从 **1** 开始（与用户界面一致，0 表示无效）
- 区间写作 `start-end`，闭区间；`start > end` 自动交换
- 分隔符兼容英文逗号、中文逗号、顿号与空格
- 解析结果**保持用户书写的先后顺序**——「重排页面」依赖这一点：
  用户写 `"5,1,3"` 就应该得到第 5 页、第 1 页、第 3 页的顺序

为什么两端各写一份而不共用一份？
桌面版是 Swift、Web 版是 Python，跨语言共享代码会把两端耦合到同一套构建链上，
与项目「两端各自可独立部署」的架构相悖。因此这里定义**同一套语义**，
并让两端的测试用相同的用例锁定行为——这正是
`Scripts/verify_output_suffix.py` 那类跨端校验脚本要防的语义漂移。
"""
from __future__ import annotations

# 分隔符：英文逗号、中文逗号、顿号与空白
_SEPARATORS = ",，、 \t"


def parse(spec: str | None) -> list[int]:
    """解析页码表达式，返回去重后的页码序列（保持书写顺序）。

    - Parameter spec: 页码表达式，例如 `"1-3,5"`。为 None 或空白时返回空列表。
    """
    if not spec or not spec.strip():
        return []
    result: list[int] = []
    seen: set[int] = set()
    for token in _tokenize(spec):
        for page in _expand(token):
            if page not in seen:
                seen.add(page)
                result.append(page)
    return result


def parse_sorted(spec: str | None) -> list[int]:
    """解析页码表达式并按页码升序返回（文档顺序）。

    与 :func:`parse` 的区别仅在于排序：删除 / 提取操作关心的是「要动哪些页」，
    顺序无关紧要，但产物中的页面顺序应当始终与原文档一致。
    """
    return sorted(parse(spec))


def _tokenize(spec: str) -> list[str]:
    """把表达式拆成若干 token，每个 token 是 `N` 或 `N-M`。"""
    tokens: list[str] = []
    current = ""
    for ch in spec:
        if ch in _SEPARATORS:
            if current:
                tokens.append(current)
                current = ""
        else:
            current += ch
    if current:
        tokens.append(current)
    return tokens


def _expand(token: str) -> list[int]:
    """展开单个 token 为具体页码。

    - `N`   → `[N]`
    - `N-M` → `[N, N+1, ..., M]`（`N > M` 时自动交换）
    - 无法解析的 token 返回空列表（静默忽略，由引擎层校验整体是否为空）
    """
    if "-" in token:
        left, _, right = token.partition("-")
        try:
            start = int(left.strip())
            end = int(right.strip())
        except ValueError:
            return []
        if start < 1 or end < 1:
            return []
        lower, upper = min(start, end), max(start, end)
        # 上限保护：避免 "1-999999999" 造成内存爆炸
        if upper - lower >= 100_000:
            return []
        return list(range(lower, upper + 1))
    try:
        value = int(token.strip())
    except ValueError:
        return []
    if value < 1:
        return []
    return [value]
