import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { LOCALES } from "../i18n/locale.ts";

type Messages = { [key: string]: string | Messages };

const read = (locale: string): Messages =>
  JSON.parse(readFileSync(new URL(`./${locale}.json`, import.meta.url), "utf8"));

const flatten = (messages: Messages, prefix = ""): [string, string][] =>
  Object.entries(messages).flatMap(([key, value]): [string, string][] =>
    typeof value === "string" ? [[prefix + key, value]] : flatten(value, `${prefix}${key}.`),
  );

/** Noms des valeurs à insérer : « {count, plural, …} » et « {name} ». */
const placeholders = (text: string) =>
  [...new Set([...text.matchAll(/\{\s*([a-zA-Z]\w*)\s*[,}]/g)].map((match) => match[1]))].sort();

const describe = (locale: string) =>
  flatten(read(locale))
    .map(([key, text]) => `${key} {${placeholders(text)}}`)
    .sort();

// D-86 : ajouter une langue ne demande que son fichier, à condition qu'il soit complet.
for (const locale of LOCALES) {
  test(`${locale} has the same texts and placeholders as ${LOCALES[0]}`, () => {
    assert.deepEqual(describe(locale), describe(LOCALES[0]));
  });

  test(`${locale} has no empty text`, () => {
    assert.deepEqual(flatten(read(locale)).filter(([, text]) => !text.trim()), []);
  });

  // D-69 : le mot du modèle ne se montre jamais.
  test(`${locale} never says "label"`, () => {
    assert.deepEqual(flatten(read(locale)).filter(([, text]) => /\blabels?\b/i.test(text)), []);
  });
}

// D-163 : sans Google, on partage par pseudonyme seulement. Ces textes-là parlent d'une adresse, et
// l'écran ne les montre que là où elle est acceptée. Un de plus doit être voulu.
test("where people share, only six texts speak of an address", () => {
  const screens = ["Access", "Folders", "Groups", "GroupLinks", "ReadingLinks", "Transfer"];
  const errors = ["Errors.person_unknown", "Errors.share_needs_pseudonym"];
  for (const locale of LOCALES) {
    const shown = flatten(read(locale)).filter(
      ([key]) => screens.includes(key.split(".")[0]) || errors.includes(key),
    );
    const keys = shown.map(([key]) => key);
    assert.deepEqual(errors.filter((key) => !keys.includes(key)), [], locale);
    assert.deepEqual(
      shown.filter(([, text]) => /e-?mail|adresse|address/i.test(text)).map(([key]) => key).sort(),
      [
        "Access.cancelWarning",
        "Access.onlyYou",
        "Access.shared",
        "Access.to",
        "Groups.inviteesHint",
        "Groups.lines.address",
      ],
      locale,
    );
  }
});
