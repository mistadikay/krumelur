"""Builds the colour font. Usage: python3 emoji/build_font.py OUTPUT.woff2"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

from drawings import G, PAL
from outlines import build, rings

ROOT = Path(__file__).parent.parent
UNITS, SCALE, ADVANCE, TOP = 1000, 1240 / 24, 1260, 945
DATE = 3881088000  # 26 December 2026, in seconds since 1904
VS16, ZWJ = "\ufe0f", "\u200d"


def glyph(geometry):
    pen = TTGlyphPen(None)
    for ring, outside in rings(geometry):
        points = [(round(x * SCALE + 10), round(TOP - y * SCALE)) for x, y in ring]
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
        if (area > 0) == outside:
            points.reverse()
        pen.moveTo(points[0])
        for point in points[1:]:
            pen.lineTo(point)
        pen.closePath()
    return pen.glyph()


def check_joined(drawn, emoji_test):
    """A joined emoji whose parts are all drawn would fall apart, so it needs a drawing too."""
    singles = {c.replace(VS16, "") for c in drawn}
    missing = []
    for line in Path(emoji_test).read_text(encoding="utf8").splitlines():
        if "; fully-qualified" not in line:
            continue
        emoji = "".join(chr(int(x, 16)) for x in line.split(";")[0].split()).replace(VS16, "")
        if ZWJ in emoji and emoji not in singles and all(part in singles for part in emoji.split(ZWJ)):
            missing.append(emoji)
    if missing:
        sys.exit("Draw these joined emojis too: " + " ".join(missing))


def main(output):
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf8"))
    name, version = manifest["name"], manifest["version"]
    check_joined(G, ROOT / "emoji/emoji-test.txt")
    titles = [title for title, _ in G.values()]
    if repeated := {t for t in titles if titles.count(t) > 1}:
        sys.exit("Give these drawings names of their own: " + ", ".join(sorted(repeated)))
    colours = list(PAL)
    empty = TTGlyphPen(None).glyph
    order = [".notdef", "vs16", "zwj"]
    glyphs = {n: empty() for n in order}
    advance = {".notdef": ADVANCE, "vs16": 0, "zwj": 0}
    cmap, layers, joined = {ord(VS16): "vs16", ord(ZWJ): "zwj"}, {}, []

    def add(glyph_name, geometry):
        order.append(glyph_name)
        glyphs[glyph_name] = glyph(geometry)
        advance[glyph_name] = ADVANCE

    for emoji, (title, parts) in G.items():
        washes, ink = build(title, parts)
        base = "e_" + title.replace("-", "_")
        if ZWJ in emoji:
            joined.append((emoji, base))
        else:
            cmap[ord(emoji[0])] = base
        layers[base] = []
        for i, (colour, wash) in enumerate(washes):
            add(f"{base}.{i}", wash)
            layers[base].append((f"{base}.{i}", colours.index(colour)))
        add(base + ".ink", ink)
        layers[base].append((base + ".ink", 0xFFFF))  # 0xFFFF is the colour of the text
        add(base, ink)

    builder = FontBuilder(UNITS, isTTF=True)
    # A fixed date, so that the same drawings always give the same file.
    major, minor, patch = map(int, version.split("."))
    builder.setupHead(unitsPerEm=UNITS, fontRevision=major + minor / 100 + patch / 1000, created=DATE, modified=DATE)
    builder.font.recalcTimestamp = False
    builder.setupGlyphOrder(order)
    builder.setupCharacterMap(cmap)
    builder.setupGlyf(glyphs)
    builder.setupHorizontalMetrics({n: (advance[n], getattr(glyphs[n], "xMin", 0) or 0) for n in order})
    builder.setupHorizontalHeader(ascent=950, descent=-250)
    builder.setupNameTable({
        "familyName": name,
        "styleName": "Regular",
        "uniqueFontIdentifier": f"{name} {version}",
        "fullName": name,
        "version": f"Version {version}",
        "psName": name,
        "copyright": "Copyright 2026 Denis Koltsov (https://github.com/mistadikay/krumelur)",
        "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
        "licenseInfoURL": "https://openfontlicense.org",
    })
    builder.setupOS2(sTypoAscender=950, sTypoDescender=-250, usWinAscent=950, usWinDescent=250)
    builder.setupPost()
    font = builder.font
    rgb = lambda h: tuple(int(h[i : i + 2], 16) / 255 for i in (1, 3, 5)) + (1,)
    font["COLR"] = buildCOLR(layers, version=0)
    font["CPAL"] = buildCPAL([[rgb(PAL[c][mode]) for c in colours] for mode in (0, 1)])
    rules = sorted(
        f"sub {' '.join(cmap[ord(c)] for c in spelling)} by {base};"
        for emoji, base in joined
        for spelling in {emoji, emoji.replace(VS16, "")}
    )
    if rules:
        addOpenTypeFeaturesFromString(font, "feature ccmp {" + "".join(rules) + "} ccmp;")
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    font.save(Path(output).with_suffix(".ttf"))
    font.flavor = "woff2"
    font.save(output)
    ranges = ",".join(f"U+{c:X}" for c in sorted(cmap))
    Path(output).with_suffix(".json").write_text(json.dumps({"name": name, "ranges": ranges}))
    print(f"{len(G)} emojis, {Path(output).stat().st_size} bytes")


if __name__ == "__main__":
    main(*sys.argv[1:])
