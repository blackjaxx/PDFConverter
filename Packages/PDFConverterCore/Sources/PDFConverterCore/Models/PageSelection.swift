import Foundation

/// 页码选择语法的解析器。
///
/// 页码选择语法（桌面版与 Web 版共用同一套语义）：
/// ```
/// "1-3,5,8-10"   →  [1, 2, 3, 5, 8, 9, 10]
/// "5"            →  [5]
/// "2-4, 4-6"     →  [2, 3, 4, 5, 6]   （区间重叠时自动合并，重复页码自动去重）
/// ```
///
/// 约定：
/// - 页码从 **1** 开始（与用户界面一致，0 表示无效）
/// - 区间写作 `start-end`，闭区间；`start > end` 会被自动交换（如 `"5-2"` → `[2,3,4,5]`）
/// - 分隔符可以是英文逗号、中文逗号或空格，混用也能解析
/// - 解析结果**保持用户书写的先后顺序**，这一点对「重排页面」很关键：
///   用户写 `"5,1,3"` 就应该得到第 5 页、第 1 页、第 3 页的顺序，
///   而不是被排序成 `1,3,5`
///
/// 为什么要有这个解析器？
/// 页面删除 / 提取 / 重排三个功能都需要用户指定页码。如果两端各写一套解析逻辑，
/// 很容易出现「桌面版认得 `1-3,5`、Web 版只认得第一个逗号前的内容」这类语义漂移，
/// 而跨端一致性正是本项目的核心承诺之一。因此这里定义一份唯一语义，
/// Swift 与 Python 两端各自实现，并用同名测试锁定行为。
public enum PageSelectionParser {
    /// 解析页码选择表达式，返回去重后的页码序列（保持书写顺序）。
    ///
    /// - Parameter spec: 页码表达式，例如 `"1-3,5"`。为 nil 或空白时返回空数组。
    /// - Returns: 页码数组，元素均 ≥ 1
    public static func parse(_ spec: String?) -> [Int] {
        guard let spec, !spec.trimmingCharacters(in: .whitespaces).isEmpty else {
            return []
        }
        var result: [Int] = []
        var seen = Set<Int>()

        for rawToken in tokenize(spec) {
            for page in expand(rawToken) {
                if seen.insert(page).inserted {
                    result.append(page)
                }
            }
        }
        return result
    }

    /// 解析页码表达式并按页码升序返回（文档顺序）。
    ///
    /// 与 ``parse(_:)`` 的区别仅在于排序：删除 / 提取操作关心的是「要动哪些页」，
    /// 顺序无关紧要，但产物中的页面顺序应当始终与原文档一致。
    public static func parseSorted(_ spec: String?) -> [Int] {
        parse(spec).sorted()
    }

    /// 把表达式拆成若干 token，每个 token 是 `N` 或 `N-M`。
    ///
    /// 分隔符兼容英文逗号、中文逗号、顿号与空白。
    private static func tokenize(_ spec: String) -> [String] {
        spec.split(whereSeparator: { $0 == "," || $0 == "，" || $0 == "、" || $0 == " " || $0 == "\t" })
            .map { String($0) }
            .filter { !$0.isEmpty }
    }

    /// 展开单个 token 为具体页码。
    ///
    /// - `N`   → `[N]`
    /// - `N-M` → `[N, N+1, ..., M]`（`N > M` 时自动交换）
    /// - 无法解析的 token 返回空数组（被静默忽略，引擎层另行校验整体是否为空）
    private static func expand(_ token: String) -> [Int] {
        if let dash = token.firstIndex(of: "-") {
            let left = String(token[token.startIndex..<dash])
            let right = String(token[token.index(after: dash)...])
            guard let start = Int(left.trimmingCharacters(in: .whitespaces)),
                  let end = Int(right.trimmingCharacters(in: .whitespaces)),
                  start >= 1, end >= 1 else {
                return []
            }
            let lower = min(start, end)
            let upper = max(start, end)
            // 上限保护：避免用户误输入 "1-999999999" 造成内存爆炸
            guard upper - lower < 100_000 else { return [] }
            return Array(lower...upper)
        }
        guard let value = Int(token.trimmingCharacters(in: .whitespaces)), value >= 1 else {
            return []
        }
        return [value]
    }
}
