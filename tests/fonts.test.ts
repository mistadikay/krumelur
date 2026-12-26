import assert from "node:assert/strict";
import { test } from "node:test";
import { withEmojiFont } from "../src/fonts.ts";

test("puts the emoji font in front of the theme's fonts", () => {
  assert.equal(withEmojiFont(' "Inter", sans-serif', "Set"), '"Set", "Inter", sans-serif');
});

test("leaves a variable alone that names no font", () => {
  assert.equal(withEmojiFont("", "Set"), null);
  assert.equal(withEmojiFont(" inherit", "Set"), null);
});

test("does not add the emoji font twice", () => {
  assert.equal(withEmojiFont('"Set", "Inter"', "Set"), null);
});
