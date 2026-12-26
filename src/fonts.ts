export const FONT_NAME = "Emoji Set Draft";

/** Where Obsidian and themes keep the names of their fonts. */
export const FONT_VARIABLES = [
  "--font-interface",
  "--font-text",
  "--font-monospace",
  "--font-print",
  "--font-mermaid",
  "--inline-title-font",
  "--h1-font",
  "--h2-font",
  "--h3-font",
  "--h4-font",
  "--h5-font",
  "--h6-font",
  "--table-header-font",
  "--file-header-font",
  "--metadata-label-font",
  "--metadata-input-font",
];

const KEYWORDS = ["inherit", "initial", "unset", "revert", "revert-layer"];

/** The same fonts with the emoji font in front, or null if there is nothing to change. */
export function withEmojiFont(fonts: string, emojiFont: string): string | null {
  const value = fonts.trim();
  if (!value || KEYWORDS.includes(value) || value.includes(emojiFont)) return null;
  return `"${emojiFont}", ${value}`;
}
