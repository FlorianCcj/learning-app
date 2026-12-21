import assert from "node:assert/strict";
import { test } from "node:test";
import { createOutbox, type Entry, type Sent } from "./outbox.ts";

const rating = (id: string): Entry => ({ id, card_id: id, part: "front", grade: "good", at: 0 });

/** Une API que l'on coupe et qui retient ce qu'elle reçoit. */
function setUp(saved?: string) {
  const device = new Map(saved ? [["ratings-to-send", saved]] : []);
  const api = { down: false, received: [] as string[], refuse: new Set<string>() };
  const memory = {
    getItem: (key: string) => device.get(key) ?? null,
    setItem: (key: string, value: string) => void device.set(key, value),
  };
  const send = async (entry: Entry): Promise<Sent> => {
    await Promise.resolve();
    if (api.down) return { refusal: { code: "network", limit: 0 } };
    api.received.push("undo" in entry ? `undo ${entry.id}` : entry.id);
    if (api.refuse.has(entry.id)) return { refusal: { code: "card_not_found", limit: 0 } };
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
  await outbox.deliver(rating("a"));
  await outbox.deliver(rating("b"));
  api.down = false;
  api.refuse.add("a");
  await outbox.retry();

  assert.deepEqual(api.received, ["a", "b"]);
  assert.equal(outbox.state().leftOut, 1);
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
