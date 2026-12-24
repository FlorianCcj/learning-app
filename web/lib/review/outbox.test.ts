import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import type { ErrorCode } from "@/lib/api/refusal";
import { ageInSeconds, createOutbox, type Entry, type Sent } from "./outbox.ts";

const rating = (id: string): Entry => ({ id, card_id: id, part: "front", grade: "good", at: 0 });

/** Une API que l'on coupe et qui retient ce qu'elle reçoit. */
function setUp(saved?: string) {
  const device = new Map(saved ? [["ratings-to-send", saved]] : []);
  const api = { down: false, received: [] as string[], refuse: new Map<string, ErrorCode>() };
  const memory = {
    getItem: (key: string) => device.get(key) ?? null,
    setItem: (key: string, value: string) => void device.set(key, value),
  };
  const send = async (entry: Entry): Promise<Sent> => {
    await Promise.resolve();
    if (api.down) return { refusal: { code: "network", limit: 0 } };
    api.received.push("undo" in entry ? `undo ${entry.id}` : entry.id);
    const code = api.refuse.get(entry.id);
    if (code) return { refusal: { code, limit: 0 } };
    return { data: { id: entry.id } as Sent["data"] };
  };
  return { api, device, memory, outbox: createOutbox(() => memory, send) };
}

test("a rating is sent at once, and the answer comes back", async () => {
  const { api, outbox } = setUp();

  assert.equal((await outbox.deliver(rating("a")))?.data?.id, "a");
  assert.deepEqual(api.received, ["a"]);
  assert.deepEqual(outbox.state(), { waiting: 0, leftOut: 0, recovered: false });
});

test("without network, ratings wait, then leave once, in order", async () => {
  const { api, outbox } = setUp();
  api.down = true;
  assert.equal(await outbox.deliver(rating("a")), undefined);
  assert.equal(await outbox.deliver(rating("b")), undefined);
  assert.equal(outbox.state().waiting, 2);

  api.down = false;
  await Promise.all([outbox.retry(), outbox.retry(), outbox.deliver(rating("c"))]);
  assert.deepEqual(api.received, ["a", "b", "c"]);
  assert.deepEqual(outbox.state(), { waiting: 0, leftOut: 0, recovered: true });
});

test("what waits survives a closed page", async () => {
  const first = setUp();
  first.api.down = true;
  await first.outbox.deliver(rating("a"));

  const { api, outbox } = setUp(first.device.get("ratings-to-send"));
  await outbox.retry();
  assert.deepEqual(api.received, ["a"]);
});

test("a rating undone without network does not count, whether it was received or not", async () => {
  const { api, outbox } = setUp();
  api.down = true;
  await outbox.deliver(rating("a"));
  await outbox.deliver({ id: "a", undo: true });
  assert.equal(outbox.state().waiting, 0);

  api.down = false;
  await outbox.retry();
  assert.deepEqual(api.received, ["a", "undo a"]);
});

test("a late rating that is refused is counted, and does not block the others", async () => {
  const { api, outbox } = setUp();
  api.down = true;
  for (const id of ["a", "malformed", "b"]) await outbox.deliver(rating(id));
  api.down = false;
  api.refuse.set("a", "card_not_found").set("malformed", "invalid_request");
  await outbox.retry();

  assert.deepEqual(api.received, ["a", "malformed", "b"]);
  assert.deepEqual(outbox.state(), { waiting: 0, leftOut: 2, recovered: true });

  // Trop vieille pour le contrat : envoyée à l'âge le plus grand, l'API dit alors pourquoi.
  const contract = JSON.parse(
    readFileSync(new URL("../api/openapi.json", import.meta.url), "utf8"),
  );
  const { maximum } = contract.components.schemas.NewRating.properties.age_seconds;
  assert.equal(ageInSeconds(0, (maximum + 1) * 1000), maximum);
  assert.equal(ageInSeconds(0, 90_000), 90);
  assert.equal(ageInSeconds(90_000, 0), 0);
});

test("a device that refuses to store anything still sends", async () => {
  const sent: string[] = [];
  const outbox = createOutbox(
    () => {
      throw new Error("denied");
    },
    async ({ id }) => {
      sent.push(id);
      return {};
    },
  );
  await outbox.deliver(rating("a"));
  await outbox.deliver(rating("b"));

  assert.deepEqual(sent, ["a", "b"]);
});

// Changer son mot de passe ferme la session : une note partie avec elle serait refusée, donc perdue.
test("what waits lets an action go first, then leaves, whether it succeeded or not", async () => {
  const events: string[] = [];
  let answer = () => {};
  const answered = () => new Promise<void>((resolve) => (answer = resolve));
  const { memory } = setUp(JSON.stringify([rating("a"), rating("b")]));
  const outbox = createOutbox(() => memory, async ({ id }) => {
    events.push(id);
    await answered();
    return {};
  });
  const settle = () => new Promise((resolve) => setImmediate(resolve));

  void outbox.retry();
  const change = outbox.hold(async () => {
    events.push("change");
    await answered();
    return "changed";
  });
  void outbox.deliver(rating("c"));
  await settle();
  assert.deepEqual(events, ["a"], "the one on its way is waited for");
  answer();
  await settle();
  assert.deepEqual(events, ["a", "change"], "the others are held");
  answer();
  assert.equal(await change, "changed"); // sans attendre « b », encore sans réponse
  for (const id of ["b", "c"]) {
    await settle();
    assert.equal(events.at(-1), id);
    answer();
  }
  await settle();
  assert.deepEqual(events, ["a", "change", "b", "c"]);
  assert.deepEqual(outbox.state(), { waiting: 0, leftOut: 0, recovered: true });

  // Un échec ne retient rien non plus, et personne d'autre n'a besoin de relancer l'envoi.
  memory.setItem("ratings-to-send", JSON.stringify([rating("d")]));
  await assert.rejects(outbox.hold(() => Promise.reject(new Error("broken"))), /broken/);
  await settle();
  assert.equal(events.at(-1), "d");
});
