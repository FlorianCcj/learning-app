import assert from "node:assert/strict";
import { test } from "node:test";
import { matches } from "./search.ts";

test("la recherche ignore les majuscules et les accents", () => {
  assert.ok(matches("ecosysteme", ["Qu'est-ce qu'un Écosystème ?", ""]));
  assert.ok(matches("ÉTÉ", ["en ete"]));
});

test("tous les mots cherchés doivent s'y trouver, recto ou verso", () => {
  const card = ["Où se trouve l'ADN ?", "Dans le noyau"];
  assert.ok(matches(" noyau  adn ", card));
  assert.ok(!matches("adn membrane", card));
  assert.ok(matches("", card));
});
