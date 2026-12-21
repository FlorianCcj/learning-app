import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { attempt, ERROR_CODES, fieldOf } from "./refusal.ts";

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
  const messages = JSON.parse(readFileSync(new URL("../../messages/fr.json", import.meta.url), "utf8"));
  assert.deepEqual(Object.keys(messages.Errors).sort(), [...ERROR_CODES].sort());
});
