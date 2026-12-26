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
const template = readFileSync("src/styles.css", "utf8").replaceAll("FONT_NAME", name).replace("FONT_RANGES", ranges);
const embedded = `data:font/woff2;base64,${readFileSync("font/Krumelur.woff2", "base64")}`;
writeFileSync("styles.css", template.replace("FONT_URL", embedded));

// The same without Obsidian's classes, for web pages that use the font on its own.
writeFileSync("font/Krumelur.css", template.slice(0, template.indexOf(".theme-dark")).trimEnd().replace("FONT_URL", "Krumelur.woff2") + "\n");
