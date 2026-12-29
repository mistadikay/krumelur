"""Builds the colour font. Usage: python3 emoji/build_font.py OUTPUT.woff2"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from fontTools import subset
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable

from drawings import G, PAIRS, PAL, PARTS, TEXT, TONES
from outlines import build, rings

ROOT = Path(__file__).parent.parent
UNITS, SCALE, ADVANCE, TOP = 1000, 1240 / 24, 1260, 945
DATE = 3881088000  # 26 December 2026, in seconds since 1904
VS16, ZWJ, KEY = "\ufe0f", "\u200d", "\u20e3"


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


def listed(emoji_test):
    """All emojis in Unicode's list, written the way phones and computers write them."""
    for line in Path(emoji_test).read_text(encoding="utf8").splitlines():
        if "; fully-qualified" in line or "; component" in line:
            yield "".join(chr(int(x, 16)) for x in line.split(";")[0].split())


def with_tone(emoji, drawn):
    """The drawing an emoji with skin tones is made from, and the colours that change."""
    tones = [c for c in emoji if c in TONES]
    plain = "".join(c for c in emoji if c not in TONES).replace(VS16, "")
    source = drawn.get(plain) or drawn.get(PAIRS.get(plain.replace(ZWJ, ""), "").replace(VS16, ""))
    if not source:
        return None
    (skin, hair), (skin2, hair2) = TONES[tones[0]], TONES[tones[-1]]
    return source, {"sand": skin, "ashen": skin, "Chair": hair, "sand2": skin2, "Chair2": hair2}


def outlines_of(item):
    return build(*item)


def spelled(emoji, cmap, variants):
    """The glyphs that a joined emoji is typed with, or nothing when it would need plain text."""
    names, chars = [], list(emoji)
    while chars:
        c = chars.pop(0)
        if ord(c) in variants:
            if not chars or chars.pop(0) != VS16:
                return None
            names.append(variants[ord(c)])
        else:
            names.append(cmap[ord(c)])
    return " ".join(names)


def vs16_table(variants):
    """The characters that a font only draws with VS16 behind them."""
    table = CmapSubtable.newSubtable(14)
    table.platformID, table.platEncID, table.language, table.cmap = 0, 5, 0xFF, {}
    table.uvsDict = {ord(VS16): sorted(variants.items())}
    return table


def web_fonts(whole, output, cmap, variants):
    """Saves the font in parts for the web, and gives the characters of each part.

    Safari, and every browser on an iPhone, skips all emojis with VS16 in a font that has a table for
    VS16. So the signs that need that table are in a small font of their own.
    """
    joiners = {ord(VS16), ord(ZWJ)}
    # An emoji joined with a sign, such as 🙂‍↔️, has to be in the font of the signs as a whole.
    # Safari would skip it there, so it gets a font with those emojis and without the table.
    with_sign = [e for e in G if ord(e[0]) in cmap and any(ord(c) in variants for c in e[1:])]
    joined = {ord(e[0]) for e in with_sign}
    signs = {*variants, ord(KEY)} | joined
    # each part: the characters it is used for, and the ones it holds
    parts = {
        "": ({*cmap} - signs | joiners, None),
        "-signs": (signs | joiners, signs | joiners),
        "-safari": (joined | joiners, {ord(c) for e in with_sign for c in e}),
    }
    options = subset.Options(layout_features=["ccmp"], notdef_outline=True)
    for suffix, (_, chars) in parts.items():
        font = TTFont(whole, recalcTimestamp=False)
        tables = font["cmap"].tables = [t for t in font["cmap"].tables if t.format != 14]
        if chars:
            for table in tables:
                table.cmap.update({c: g for c, g in variants.items() if table.format == 12 or c <= 0xFFFF})
            subsetter = subset.Subsetter(options)
            subsetter.populate(unicodes=chars)
            subsetter.subset(font)
        if suffix == "-signs":
            for table in font["cmap"].tables:
                table.cmap = {c: g for c, g in table.cmap.items() if c not in variants}
            font["cmap"].tables.append(vs16_table(variants))
        font.flavor = "woff2"
        font.save(output.with_name(f"{output.stem}{suffix}.woff2"))
    return {suffix: ",".join(f"U+{c:X}" for c in sorted(used)) for suffix, (used, _) in parts.items()}


def main(output):
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf8"))
    name, version = manifest["name"], manifest["version"]
    titles = [title for title, _ in G.values()]
    if repeated := {t for t in titles if titles.count(t) > 1}:
        sys.exit("Give these drawings names of their own: " + ", ".join(sorted(repeated)))
    colours = list(PAL)
    empty = TTGlyphPen(None).glyph
    order = [".notdef", "vs16", "zwj"]
    glyphs = {n: empty() for n in order}
    # A character that no font has must stay visible as a box.
    box = TTGlyphPen(None)
    for corners in ([(150, 0), (150, 700), (650, 700), (650, 0)], [(200, 50), (600, 50), (600, 650), (200, 650)]):
        box.moveTo(corners[0])
        for corner in corners[1:]:
            box.lineTo(corner)
        box.closePath()
    glyphs[".notdef"] = box.glyph()
    advance = {".notdef": ADVANCE, "vs16": 0, "zwj": 0}
    # variants: characters that are only an emoji with VS16 behind them, and plain text without it
    cmap, variants, layers, joined, shapes = {ord(VS16): "vs16", ord(ZWJ): "zwj"}, {}, {}, [], {}

    def add(glyph_name, drawn, width=ADVANCE):
        order.append(glyph_name)
        glyphs[glyph_name] = drawn
        advance[glyph_name] = width

    def shape(geometry):
        """The glyph with this outline. Emojis share the outlines they have in common."""
        drawn = glyph(geometry)
        key = (tuple(getattr(drawn, "coordinates", ())), tuple(getattr(drawn, "endPtsOfContours", ())))
        if key not in shapes:
            shapes[key] = f"s{len(shapes)}"
            add(shapes[key], drawn)
        return shapes[key]

    def add_emoji(emoji, base, washes, ink):
        layers[base] = [(wash, colours.index(colour)) for colour, wash in washes]
        layers[base].append((ink, 0xFFFF))  # 0xFFFF is the colour of the text
        pen = TTGlyphPen(glyphs)
        pen.addComponent(ink, (1, 0, 0, 1, 0, 0))
        add(base, pen.glyph())
        single = emoji.replace(VS16, "")
        if len(single) > 1:
            joined.append((emoji, base))
        elif single in TEXT:
            variants[ord(single)] = base
        else:
            cmap[ord(single)] = base

    for c in PARTS:
        cmap[ord(c)] = f"part_{ord(c):x}"
        add(cmap[ord(c)], empty(), 0)
    drawn, washes_of = {e.replace(VS16, ""): e for e in G}, {}
    with Pool() as pool:
        outlines = pool.map(outlines_of, G.values(), chunksize=8)
    for (emoji, (title, _)), (washes, ink) in zip(G.items(), outlines):
        base = "e_" + title.replace("-", "_")
        washes_of[emoji] = base, [(colour, shape(wash)) for colour, wash in washes], shape(ink)
        add_emoji(emoji, *washes_of[emoji])
    missing = []
    for emoji in listed(ROOT / "emoji/emoji-test.txt"):
        if emoji.replace(VS16, "") in drawn:
            continue
        toned = with_tone(emoji, drawn) if any(c in TONES for c in emoji) else None
        if not toned:
            missing.append(emoji)
            continue
        source, change = toned
        base, washes, ink = washes_of[source]
        tone_name = "".join(f"{ord(c):x}"[-1] for c in emoji if c in TONES)
        spelling = "_two" if emoji.replace(VS16, "").count(ZWJ) > source.replace(VS16, "").count(ZWJ) else ""
        add_emoji(emoji, f"{base}.{tone_name}{spelling}", [(change.get(c, c), wash) for c, wash in washes], ink)
    if missing:
        sys.exit("Draw these too, or they fall apart or look like the device's own: " + " ".join(missing))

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
    font["cmap"].tables.append(vs16_table(variants))
    rules = sorted(
        f"sub {glyph_names} by {base};"
        for emoji, base in joined
        for spelling in {emoji, emoji.replace(VS16, "")}
        if (glyph_names := spelled(spelling, cmap, variants))
    )
    if rules:
        addOpenTypeFeaturesFromString(font, "feature ccmp {" + "".join(rules) + "} ccmp;")
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    whole = output.with_suffix(".ttf")
    font.save(whole)
    ranges = web_fonts(whole, output, cmap, variants)
    output.with_suffix(".json").write_text(json.dumps({"name": name, "ranges": ranges}))
    size = sum(file.stat().st_size for file in output.parent.glob("*.woff2"))
    print(f"{len(washes_of)} drawings, {len(layers)} emojis, {size} bytes")


if __name__ == "__main__":
    main(*sys.argv[1:])
