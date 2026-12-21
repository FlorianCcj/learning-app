import { browserApi } from "./browser";
import { attempt, toRefusal, type Refusal } from "./refusal";
import type { components } from "./schema";

export type Correction = components["schemas"]["CardCorrection"];
type Answer = components["schemas"]["OutcomeAnswer"] & { undo_seconds?: number };
/** Ce qui a été fait, et ce qui a été laissé tel quel, regroupé par raison. */
export type Outcome = {
  done: string[];
  kept: { refusal: Refusal; count: number }[];
  undoSeconds?: number;
};

// L'API en accepte autant par requête : au-delà, on en envoie plusieurs.
const MAX_CARDS = 500;

async function inParts<Item>(
  items: Item[],
  send: (part: Item[]) => Promise<{ data?: Answer; error?: object }>,
): Promise<Outcome | Refusal> {
  const outcome: Outcome = { done: [], kept: [] };
  for (let start = 0; start < items.length; start += MAX_CARDS) {
    const { data, refusal } = await attempt(send(items.slice(start, start + MAX_CARDS)));
    if (refusal) {
      // Ce qui est déjà fait reste fait : on le montre, et la suite comme laissée telle quelle.
      if (start === 0) return refusal;
      outcome.kept.push({ refusal, count: items.length - start });
      break;
    }
    outcome.done.push(...data.done);
    outcome.undoSeconds = data.undo_seconds;
    for (const { code, limit } of data.refused) {
      const known = outcome.kept.find(({ refusal }) => refusal.code === code);
      if (known) known.count += 1;
      else outcome.kept.push({ refusal: toRefusal({ detail: code, limit }), count: 1 });
    }
  }
  return outcome;
}

/** Les mêmes gestes que sur une carte, sur plusieurs (D-100). Chacune garde ses règles. */
export const onSelection = {
  delete: (ids: string[]) =>
    inParts(ids, (card_ids) => browserApi.POST("/api/selection/delete", { body: { card_ids } })),
  restore: (ids: string[]) =>
    inParts(ids, (card_ids) => browserApi.POST("/api/selection/restore", { body: { card_ids } })),
  suspend: (ids: string[]) =>
    inParts(ids, (card_ids) => browserApi.POST("/api/selection/suspend", { body: { card_ids } })),
  move: (ids: string[], deck_id: string) =>
    inParts(ids, (card_ids) =>
      browserApi.POST("/api/selection/move", { body: { card_ids, deck_id } }),
    ),
  label: (ids: string[], names: string[]) =>
    inParts(ids, (card_ids) =>
      browserApi.POST("/api/selection/label", { body: { card_ids, names } }),
    ),
  correct: (corrections: Correction[]) =>
    inParts(corrections, (cards) => browserApi.POST("/api/selection/correct", { body: { cards } })),
};

export const isRefusal = (result: Outcome | Refusal): result is Refusal => "code" in result;
