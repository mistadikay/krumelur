import CoreText
import Foundation
let words = ["\u{26A0}", "\u{26A0}\u{FE0F}", "\u{2764}\u{FE0F}", "1\u{FE0F}\u{20E3}", "\u{1F642}", "\u{1F642}\u{200D}\u{2194}\u{FE0F}", "\u{1F44D}\u{1F3FD}", "\u{1F3F3}\u{FE0F}\u{200D}\u{1F308}"]
for name in CommandLine.arguments.dropFirst() {
  let data = try! Data(contentsOf: URL(fileURLWithPath: name)) as CFData
  guard let d = CTFontManagerCreateFontDescriptorFromData(data) else { print(name, "NOT LOADED"); continue }
  let font = CTFontCreateWithFontDescriptor(d, 32, nil)
  let t = CTFontGetSymbolicTraits(font).rawValue
  print("==", name, "color trait:", t & (1 << 13) != 0, "traits:", String(t, radix: 16))
  for (label, s) in [("FE0F", "\u{FE0F}"), ("200D", "\u{200D}"), ("26A0", "\u{26A0}"), ("26A0+FE0F", "\u{26A0}\u{FE0F}"), ("1+FE0F", "1\u{FE0F}")] {
    let u = Array(s.utf16); var g = [CGGlyph](repeating: 0, count: u.count)
    let ok = CTFontGetGlyphsForCharacters(font, u, &g, u.count); print("  glyphs", label, ok, g)
  }
  for w in words {
    let a = CFAttributedStringCreate(nil, w as CFString, [kCTFontAttributeName: font] as CFDictionary)!
    let runs = CTLineGetGlyphRuns(CTLineCreateWithAttributedString(a)) as! [CTRun]
    let r = runs.map { r -> String in
      let f = (CTRunGetAttributes(r) as NSDictionary)[kCTFontAttributeName as String] as! CTFont
      var g = [CGGlyph](repeating: 0, count: CTRunGetGlyphCount(r)); CTRunGetGlyphs(r, CFRange(location: 0, length: 0), &g)
      return "\(CTFontCopyPostScriptName(f)) \(g)" }
    print("  line", w.unicodeScalars.map { String($0.value, radix: 16) }.joined(separator: " "), "->", r.joined(separator: " + "))
  }
}
