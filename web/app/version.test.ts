import assert from "node:assert/strict";
import { test } from "node:test";
import { describeVersions } from "./version.ts";

test("shows one version when the site and the API match", () => {
  const v = { version: "v0.4.0", commit: "7cdcde6" };
  assert.equal(describeVersions(v, v), "v0.4.0 · 7cdcde6");
});

test("does not repeat a commit already in the version", () => {
  const v = { version: "v0.4.0-3-g7cdcde6-dirty", commit: "7cdcde6" };
  assert.equal(describeVersions(v, v), "v0.4.0-3-g7cdcde6-dirty");
});

test("shows both versions when they differ", () => {
  assert.equal(
    describeVersions(
      { version: "v0.4.0", commit: "7cdcde6" },
      { version: "v0.3.0", commit: "1111111" },
    ),
    "Web v0.4.0 · 7cdcde6 — API v0.3.0 · 1111111",
  );
});

test("shows the site version alone when the API does not answer", () => {
  assert.equal(describeVersions({ version: "dev", commit: null }, null), "dev");
});
