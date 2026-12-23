import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import createClient from "openapi-fetch";
import { attempt, ERROR_CODES, fieldOf, refused, shownCode } from "./refusal.ts";
import type { paths } from "./schema.ts";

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

// Par la vraie bibliothèque : selon les en-têtes, elle rend une erreur vide "" ou undefined.
test("an error without content is never a success", async () => {
  const change = (answer: () => Response) => {
    const api = createClient<paths>({ baseUrl: "http://site.test", fetch: async () => answer() });
    const body = { current_password: "before", new_password: "after" };
    return refused(api.PUT("/api/auth/password", { body }));
  };
  for (const headers of [undefined, { "Content-Length": "0" }]) {
    const refusal = await change(() => new Response(null, { status: 502, headers }));
    assert.equal(refusal && shownCode(refusal), "http_502", JSON.stringify(headers));
  }

  assert.equal(await change(() => new Response(null, { status: 204 })), undefined);
  const wrong = Response.json({ detail: "current_password_wrong" }, { status: 422 });
  assert.equal((await change(() => wrong))?.code, "current_password_wrong");
  const lost = await change(() => {
    throw new TypeError("Failed to fetch");
  });
  assert.equal(lost?.code, "network");
});
