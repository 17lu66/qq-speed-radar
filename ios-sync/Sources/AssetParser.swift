import Foundation

struct AssetParser {
    static let aliases: [(String, String)] = [("鑽石", "钻石"), ("點券", "点券"), ("金幣", "金币"), ("著裝度", "着装度")]
    // Only accept explicitly labelled integer balances; never persist arbitrary recognized text.
    static func parse(_ lines: [String]) -> [String: Int] {
        var found: [String: Set<Int>] = [:]
        for line in lines {
            for (label, simplified) in aliases {
                let pattern = "(?:\(label)|\(simplified))[：: ]*([0-9][0-9,，]{0,12})(?![0-9.,，万萬])"
                guard let re = try? NSRegularExpression(pattern: pattern) else { continue }
                let ns = line as NSString
                for m in re.matches(in: line, range: NSRange(location: 0, length: ns.length)) {
                    let digits = ns.substring(with: m.range(at: 1)).replacingOccurrences(of: ",", with: "").replacingOccurrences(of: "，", with: "")
                    if let n = Int(digits), n <= 999_999_999 { found[label, default: []].insert(n) }
                }
            }
        }
        return found.compactMapValues { $0.count == 1 ? $0.first : nil }
    }
}
