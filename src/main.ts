import { Plugin } from "obsidian";
import { FONT_NAME, FONT_VARIABLES, withEmojiFont } from "./fonts";

/**
 * The font itself is in styles.css. All that is left to do is to put it first
 * wherever Obsidian or the theme names a font. It only has emojis, so letters
 * and digits keep their own font.
 */
export default class KrumelurPlugin extends Plugin {
  private windows = new Map<Window, MutationObserver>();

  onload() {
    this.add(window);
    this.app.workspace.onLayoutReady(() => {
      this.app.workspace.iterateAllLeaves((leaf) => this.add(leaf.view.containerEl.win));
    });
    this.registerEvent(this.app.workspace.on("window-open", (_, win) => this.add(win)));
    this.registerEvent(this.app.workspace.on("window-close", (_, win) => this.remove(win)));
    this.registerEvent(this.app.workspace.on("css-change", () => this.windows.forEach((_, win) => this.apply(win))));
  }

  onunload() {
    this.windows.forEach((_, win) => {
      this.clear(win);
      this.remove(win);
    });
  }

  private add(win: Window) {
    if (this.windows.has(win)) return;
    // Themes can change fonts with a class on the body, and Style Settings puts
    // its classes back only after css-change.
    const observer = new MutationObserver(() => this.apply(win));
    observer.observe(win.document.body, { attributes: true, attributeFilter: ["class"] });
    this.windows.set(win, observer);
    this.apply(win);
  }

  private remove(win: Window) {
    this.windows.get(win)?.disconnect();
    this.windows.delete(win);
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
