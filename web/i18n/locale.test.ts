import assert from "node:assert/strict";
import { test } from "node:test";
import { chooseLocale } from "./locale.ts";

// D-87, CA-57 : français si le navigateur est en français, anglais sinon.
for (const [accept, expected] of [
  ["fr-FR,fr;q=0.9,en;q=0.8", "fr"],
  ["fr-CH", "fr"],
  ["FR", "fr"],
  ["en-GB,en;q=0.9,fr;q=0.8", "en"],
  ["en;q=0.5, fr;q=0.9", "fr"],
  ["de-DE,de;q=0.9,fr;q=0.8", "en"],
  ["fry", "en"], // frison
  ["*", "en"],
  [";;,q=", "en"],
  ["", "en"],
  [null, "en"],
] as const) {
  test(`without a choice, a browser in "${accept}" gets ${expected}`, () => {
    assert.equal(chooseLocale(undefined, accept), expected);
  });
}

test("the choice of the person wins over the browser", () => {
  assert.equal(chooseLocale("en", "fr-FR"), "en");
  assert.equal(chooseLocale("fr", "en-US"), "fr");
});

test("an unknown choice is ignored", () => {
  assert.equal(chooseLocale("../../etc/passwd", "fr-FR"), "fr");
});
