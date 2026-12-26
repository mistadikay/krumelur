"""A page with every emoji on light and dark paper, to check the drawings by eye.
Usage: python3 tools/sheet.py OUTPUT.html [FIRST [LAST]]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "emoji"))
from drawings import G, PAL
from outlines import build, dpath


def svg(emoji, dark, size):
    washes, ink = build(*G[emoji])
    paths = [f'<path fill="{PAL[c][dark]}" d="{dpath(u)}"/>' for c, u in washes]
    paths.append(f'<path fill="{["#3B2F25", "#EADFCF"][dark]}" d="{dpath(ink)}"/>')
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" style="overflow:visible">{"".join(paths)}</svg>'


output, first, last = sys.argv[1], *(int(a) for a in (sys.argv[2:] + ["0", "9999"][len(sys.argv) - 2 :]))
chosen = list(G)[first:last]
html = '<body style="margin:0">'
for dark, paper in enumerate(("#FBF6EA", "#2B2724")):
    for size, gap in ((84, 18), (19, 10)):
        html += f'<div style="background:{paper};padding:16px;display:flex;flex-wrap:wrap;gap:{gap}px;width:1310px">'
        html += "".join(svg(e, dark, size) for e in chosen) + "</div>"
Path(output).write_text(html)
