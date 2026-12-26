# Krumelur

Emojis drawn as one ink line with a soft wash of color. *Krumelur* is Swedish for a squiggle, the kind you draw in the margin.

![The emojis on light and on dark paper](docs/emojis.png)

Krumelur is a font, and an Obsidian plugin that turns the font on. It works with any theme: in your notes, the editor, the file list and the tabs.

- **Your notes stay as they are.** Only the way an emoji looks changes. Search, copy and paste see the same characters as before.
- **The line has the color of your text**, so emojis fit light and dark themes, links and headings.
- **Emojis that are not drawn yet** look the way they do on your device. That includes flags and skin tones.
- **Nothing is downloaded.** The font is part of the plugin.

## How it is made

`emoji/drawings.py` holds every drawing as a few shapes on a 24 by 24 grid. `emoji/outlines.py` gives the line its uneven edge, and `emoji/build_font.py` makes a color font with a light and a dark palette. The plugin puts that font in front of the ones your theme uses. The font has nothing but emojis, so letters and digits do not change.

```sh
pip install -r emoji/requirements.txt
npm install
npm run font    # makes build/font.woff2 and build/font.ttf
npm run build   # makes main.js and styles.css
npm test
python3 tools/sheet.py sheet.html   # a page to check the drawings by eye
```

### Drawing a new emoji

- One ink line and one or two washes, no more.
- Look at it at 16 px, in light and in dark, before anything else. Dense drawings need thinner lines.
- Keep what tells emojis apart. The signs for dates and priorities in the Tasks plugin have to differ at a glance.
- A joined emoji, such as ❤️‍🔥, falls apart when we have both of its parts but not the whole. The build stops and names it.

### Checking a batch

Look at every new drawing at about 100 px and at 18 px, in light and in dark, next to the ones we already have. Fix it if any of these is true:

- A line stops short, pokes out or crosses another by accident. A leftover speck counts too.
- A wash has slipped so far that it reads as a separate blob or a second outline.
- Details vanish on one of the two papers. White areas with details on them use `paper`, not `Cwhite`.
- It looks like something else, such as a violin like a guitar or icicles like a beard.
- It is not symmetric where it should be, or it is heavier, larger or more detailed than its neighbours.
- You need the name to know what it is at 18 px.

When a check finds something, look at the older drawings for the same mistake.

The list of emojis in `emoji/emoji-test.txt` comes from [Unicode](https://www.unicode.org/license.txt).

## License

The code is under the [MIT license](LICENSE). The font and the drawings in `emoji/drawings.py` are under the [SIL Open Font License 1.1](emoji/OFL.txt).
