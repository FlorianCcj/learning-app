import assert from "node:assert/strict";
import { test } from "node:test";
import { byReason, firstLines, type Note } from "./notes.ts";

const note = (reason: Note["reason"], line: number): Note => ({ reason, line, text: "" });

test("les motifs sont regroupés, dans l'ordre du rapport", () => {
  const notes = [note("back_empty", 14), note("duplicate", 20), note("back_empty", 57)];
  assert.deepEqual(
    byReason(notes).map(({ reason, notes }) => [reason, firstLines(notes)]),
    [
      ["back_empty", "14, 57"],
      ["duplicate", "20"],
    ],
  );
});

test("une longue liste de lignes est coupée", () => {
  const many = Array.from({ length: 12 }, (_, index) => note("back_empty", index + 1));
  assert.equal(firstLines(many, 3), "1, 2, 3…");
});
