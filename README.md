# Krumelur

*Krumelur* is Swedish for a squiggle, the kind you draw in the margin. These are emojis in that spirit: one ink line and a soft wash of color.

![The emojis on light and on dark paper](docs/emojis.png)

Krumelur is a font, with a small Obsidian plugin that turns it on in your notes, the editor, the file list and the tabs. It works with any theme.

- **Your notes stay as they are.** Only the look of an emoji changes. Search, copy and paste work as before.
- **The line follows your text**, in light and dark, in links and headings.
- **The set is complete**: all 3,963 emojis in Unicode's list, every flag and skin tone included.
- **Plain text stays plain.** A 1, a # or a ↗ is only drawn when it is typed as an emoji, such as 1️⃣ or ↗️. On an iPhone, on an iPad and in Safari these 42 digits and signs keep the look of the device.
- **Nothing is downloaded.** The font is part of the plugin.

## Use it in Obsidian

Open **Settings → Community plugins → Browse**, search for [Krumelur](https://community.obsidian.md/plugins/krumelur), install it and turn it on. There is nothing to set up.

Or do it by hand: put `main.js`, `manifest.json` and `styles.css` from the [latest release](https://github.com/mistadikay/krumelur/releases/latest) in `.obsidian/plugins/krumelur` in your vault, reload Obsidian and turn on Krumelur under **Community plugins**.

If you would like paper to go with the ink, try [Vignette](https://github.com/mistadikay/vignette-theme), our theme for Obsidian.

## Use the font on a web page

`krumelur-font.zip` in the [latest release](https://github.com/mistadikay/krumelur/releases/latest) has the font as `.woff2` and `.ttf`, and a stylesheet that loads it. Keep the stylesheet next to the `.woff2` files, and name Krumelur before your own fonts:

```html
<link rel="stylesheet" href="Krumelur.css">
<style>
  body { font-family: "Krumelur", system-ui, sans-serif; }

  /* deeper colors, for light text on a dark background */
  .dark { font-palette: --krumelur-dark; }
</style>
```

Everything but the drawn emojis keeps your own fonts and line height.

## How it is made

Every emoji is a few shapes on a 24 by 24 grid, in `emoji/drawings.py`, and the flags are in `emoji/flags.py`. Coats of arms, maps and script on flags are in `emoji/emblems.py`: simplified from the public-domain flags in [Google's collection](https://github.com/googlefonts/noto-emoji/tree/main/third_party/region-flags), and for Bolivia from [flag-icons](https://github.com/lipis/flag-icons). Skin tones are the same drawings in other colors, so they add little to the size. `emoji/outlines.py` gives the line its uneven edge, and `emoji/build_font.py` makes a color font with a light and a dark palette. The plugin puts that font in front of your theme's own. It has nothing but emojis, so letters and digits do not change.

```sh
pip install -r emoji/requirements.txt
npm install
npm run font    # makes the font in font/, after a change to the drawings
npm run build   # makes main.js and styles.css
npm test
python3 tools/sheet.py sheet.html   # a page to check the drawings by eye
```

### Drawing a new emoji

- One ink line and one or two washes, no more.
- Look at it at 16 px first, in light and in dark. Dense drawings need thinner lines.
- Keep what tells emojis apart. The Tasks plugin's signs for dates and priorities have to differ at a glance.
- A joined emoji, such as ❤️‍🔥, falls apart when we have its parts but not the whole. The build stops and names every emoji in Unicode's list that is missing.
- Paint skin with `sand` and hair with `Chair`, and nothing else with them: a skin tone changes both. The second person in a pair goes through `second`.
- A character that notes also use as plain text, such as ↗ or a digit, goes in `TEXT`. The font then draws it only when it is typed as an emoji. This takes a table in the font, and Safari skips every emoji with the invisible U+FE0F, such as ⚠️, in a font that has one. So these signs are in `Krumelur-signs.woff2`, and `Krumelur.woff2` must never get that table.

### Checking a batch

Look at every new drawing at about 100 px and at 18 px, in light and in dark, next to the ones we already have. Fix it if:

- A line stops short, pokes out or crosses another by accident, or leaves a speck behind.
- A wash has slipped so far that it reads as a separate blob or a second outline.
- Details vanish on one of the two papers. White areas with details on them use `paper`, not `Cwhite`.
- It looks like something else: a violin like a guitar, icicles like a beard.
- It is crooked where it should be symmetric.
- It is heavier, larger or more detailed than its neighbours.
- You need the name to know what it is at 18 px.

When you find something, look for the same mistake in the older drawings.

### Making a release

Raise the version in `manifest.json`, run `npm run font`, and describe the version in `CHANGELOG.md`. When that reaches `main`, GitHub builds and publishes the release.

The list of emojis in `emoji/emoji-test.txt` comes from [Unicode](https://www.unicode.org/license.txt).

## License

The code is under the [MIT license](LICENSE). The font and the drawings in `emoji/drawings.py`, `emoji/flags.py` and `emoji/emblems.py` are under the [SIL Open Font License 1.1](emoji/OFL.txt).
