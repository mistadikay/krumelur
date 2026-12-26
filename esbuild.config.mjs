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

const { name, ranges } = JSON.parse(readFileSync("build/font.json", "utf8"));
const styles = readFileSync("src/styles.css", "utf8")
  .replaceAll("FONT_NAME", name)
  .replace("FONT_RANGES", ranges)
  .replace("FONT_DATA", readFileSync("build/font.woff2", "base64"));
writeFileSync("styles.css", styles);
