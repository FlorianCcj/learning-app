import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { attempt, ERROR_CODES, fieldOf, shownCode } from "./refusal.ts";

const FIELDS = ["front", "back"] as const;

test("an accepted call gives its data", async () => {
  assert.deepEqual(await attempt(Promise.resolve({ data: [] })), { data: [] });
});

test("a refusal keeps its code and its limit", async () => {
  const { refusal } = await attempt(
    Promise.resolve({ error: { detail: "front_too_long", limit: 10000 } }),
  );
  assert.deepEqual(refusal, { code: "front_too_long", limit: 10000 });
  assert.equal(fieldOf(refusal, FIELDS), "front");
});

test("a lost network is a refusal, about no field", async () => {
  const { refusal } = await attempt(Promise.reject(new TypeError("Failed to fetch")));
  assert.equal(refusal?.code, "network");
  assert.equal(fieldOf(refusal, FIELDS), undefined);
});

for (const error of [{ detail: "brand_new_code" }, {}, undefined]) {
  test(`an unknown answer, ${JSON.stringify(error)}, has a text too`, async () => {
    assert.equal((await attempt(Promise.resolve({ error }))).refusal?.code, "unexpected");
  });
}

test("every code has a text", () => {
  const messages = JSON.parse(
    readFileSync(new URL("../../messages/fr.json", import.meta.url), "utf8"),
  );
  assert.deepEqual(Object.keys(messages.Errors).sort(), [...ERROR_CODES].sort());
});

// D-150 : chaque erreur montre un code qui dit d'où elle vient, même quand le site ne la connaît pas.
test("a known refusal shows its own code", async () => {
  const { refusal } = await attempt(
    Promise.resolve({ error: { detail: "anki_too_slow", limit: 10 } }),
  );
  assert.equal(refusal && shownCode(refusal), "anki_too_slow");
});

test("an unknown code is shown as the API sent it", async () => {
  const { refusal } = await attempt(Promise.resolve({ error: { detail: "brand_new_code" } }));
  assert.equal(refusal && shownCode(refusal), "brand_new_code");
});

test("an answer without code shows its HTTP status", async () => {
  const { refusal } = await attempt(
    Promise.resolve({ error: {}, response: new Response(null, { status: 502 }) }),
  );
  assert.equal(refusal && shownCode(refusal), "http_502");
});

test("a lost network shows network", async () => {
  const { refusal } = await attempt(Promise.reject(new TypeError("Failed to fetch")));
  assert.equal(refusal && shownCode(refusal), "network");
});
