import assert from "node:assert/strict";
import { test } from "node:test";
import { nextCard, newRatingId, withCard, withoutCard } from "./queue.ts";

const NOW = Date.parse("2026-12-20T12:00:00Z");
const card = (id: string, again_at: string | null = null, part = "front") => ({
  id,
  part,
  again_at,
});
const later = card("later", "2026-12-20T12:08:00Z");
const sooner = card("sooner", "2026-12-20T12:03:00Z");

test("a failed card waits while others remain", () => {
  assert.equal(nextCard([later, card("new")], NOW)?.id, "new");
});

test("a failed card comes back as soon as its wait is over", () => {
  assert.equal(nextCard([card("new"), later, sooner], NOW + 4 * 60_000)?.id, "sooner");
});

test("when only failed cards remain, they come back at once, the first one first", () => {
  assert.equal(nextCard([later, sooner], NOW)?.id, "sooner");
  assert.equal(nextCard([], NOW), undefined);
});

test("a card is in the queue only once", () => {
  assert.deepEqual(withCard([card("a"), card("b")], later), [card("a"), card("b"), later]);
  assert.deepEqual(withCard([card("a"), later], later), [card("a"), later]);
  assert.deepEqual(withoutCard([card("a"), later], card("a")), [later]);
});

test("the two ways of a card are two things to review", () => {
  const back = card("a", null, "back");
  assert.deepEqual(withoutCard([card("a"), back], card("a")), [back]);
});

test("a rating has its own identifier, even without a secure connection", () => {
  const ids = [newRatingId(), newRatingId()];
  assert.notEqual(ids[0], ids[1]);
  for (const id of ids) assert.match(id, /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/);
});
