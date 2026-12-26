import { Plugin } from "obsidian";
import { FONT_NAME, FONT_VARIABLES, withEmojiFont } from "./fonts";

/**
 * The font itself is in styles.css. All that is left to do is to put it first
 * wherever Obsidian or the theme names a font. It only has emojis, so letters
 * and digits keep their own font.
 */
export default class EmojiSetPlugin extends Plugin {
  private windows = new Set<Window>();

  onload() {
    this.add(window);
    this.app.workspace.onLayoutReady(() => {
      this.app.workspace.iterateAllLeaves((leaf) => this.add(leaf.view.containerEl.win));
    });
    this.registerEvent(this.app.workspace.on("window-open", (_, win) => this.add(win)));
    this.registerEvent(this.app.workspace.on("window-close", (_, win) => this.windows.delete(win)));
    this.registerEvent(this.app.workspace.on("css-change", () => this.windows.forEach((win) => this.apply(win))));
  }

  onunload() {
    this.windows.forEach((win) => this.clear(win));
  }

  private add(win: Window) {
    if (this.windows.has(win)) return;
    this.windows.add(win);
    this.apply(win);
  }

  private apply(win: Window) {
    this.clear(win);
    const styles = win.getComputedStyle(win.document.body);
    const fonts = FONT_VARIABLES.map((name) => [name, withEmojiFont(styles.getPropertyValue(name), FONT_NAME)] as const);
    for (const [name, value] of fonts) {
      if (value) win.document.body.style.setProperty(name, value);
    }
  }

  private clear(win: Window) {
    for (const name of FONT_VARIABLES) win.document.body.style.removeProperty(name);
  }
}
