import esbuild from "esbuild";
import { readFileSync, writeFileSync } from "node:fs";

await esbuild.build({
  entryPoints: ["src/main.ts"],
  bundle: true,
  external: ["obsidian"],
  format: "cjs",
  target: "es2020",
  outfile: "main.js",
});

const { name, ranges } = JSON.parse(readFileSync("font/Krumelur.json", "utf8"));
const template = readFileSync("src/styles.css", "utf8")
  .replaceAll("FONT_NAME", name)
  .replace(/FONT_RANGES(-\w+)?/g, (_, part = "") => ranges[part]);
const withFonts = (css, url) => css.replace(/FONT_URL(-\w+)?/g, (_, part = "") => url(`Krumelur${part}.woff2`));
const embedded = (file) => `data:font/woff2;base64,${readFileSync(`font/${file}`, "base64")}`;
writeFileSync("styles.css", withFonts(template, embedded));

// The same without Obsidian's classes, for web pages that use the font on its own.
const page = template.slice(0, template.indexOf(".theme-dark")).trimEnd() + "\n";
writeFileSync("font/Krumelur.css", withFonts(page, (file) => file));
