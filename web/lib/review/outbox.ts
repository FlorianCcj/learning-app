// Les notes données, gardées sur l'appareil tant que l'API ne les a pas reçues (D-101).

import type { ErrorCode } from "@/lib/api/refusal";
import type { Grade, ReviewCard } from "./types";

type Rating = { id: string; card_id: string; part: string; grade: Grade; at: number };
/** Annuler part aussi plus tard : l'API a peut-être reçu la note sans pouvoir le dire. */
type Undo = { id: string; undo: true };
export type Entry = Rating | Undo;

/** Ce que l'API répond : la carte dans son nouvel état, ou un refus. */
export type Sent = {
  data?: ReviewCard;
  refusal?: { code: ErrorCode; limit: number };
};

export type OutboxState = {
  /** Notes données qui ne sont pas encore parties. */
  waiting: number;
  /** Notes envoyées plus tard et refusées. */
  leftOut: number;
  /** Des notes attendaient, et tout est parti. */
  recovered: boolean;
};

type Memory = Pick<Storage, "getItem" | "setItem">;

const KEY = "ratings-to-send";
export const NOTHING: OutboxState = { waiting: 0, leftOut: 0, recovered: false };
/** Refus qui ne disent rien de la note elle-même : on réessaiera. Tout autre refus parle d'elle
 * et ne changera pas : la garder bloquerait les suivantes. */
const TRY_AGAIN: readonly ErrorCode[] = ["network", "too_many_requests", "unexpected"];

/** L'âge le plus grand que l'API lit : `YEAR`, dans routes/review.py. */
const MAX_AGE_SECONDS = 366 * 24 * 3600;
/** Une note encore plus vieille part avec cet âge : l'API répond alors qu'elle l'est trop, tant que
 * OFFLINE_RATING_MAX_DAYS ne dépasse pas 365. */
export const ageInSeconds = (at: number, now: number) =>
  Math.min(MAX_AGE_SECONDS, Math.max(0, Math.round((now - at) / 1000)));

const isUndo = (entry: Entry): entry is Undo => "undo" in entry;

/** Une note annulée avant de partir n'attend plus. */
function countWaiting(entries: readonly Entry[]) {
  const undone = new Set(entries.filter(isUndo).map(({ id }) => id));
  return entries.filter((entry) => !isUndo(entry) && !undone.has(entry.id)).length;
}

export function createOutbox(memory: () => Memory | undefined, send: (entry: Entry) => Promise<Sent>) {
  // Copie de secours : un navigateur peut refuser d'écrire sur l'appareil.
  let unsaved: Entry[] = [];
  let state = NOTHING;
  let sending: Promise<void> | undefined;
  // La dernière note partie, et ce qui retient les suivantes : voir `hold`.
  let onItsWay: Promise<Sent> | undefined;
  let held: Promise<void> | undefined;
  const results = new Map<string, Sent>();
  const listeners = new Set<() => void>();

  function read(): Entry[] {
    try {
      const saved = memory()?.getItem(KEY);
      return saved ? (JSON.parse(saved) as Entry[]) : unsaved;
    } catch {
      return unsaved;
    }
  }

  function write(entries: Entry[]) {
    unsaved = entries;
    try {
      memory()?.setItem(KEY, JSON.stringify(entries));
    } catch {
      // Les notes restent en mémoire, jusqu'à la fermeture de la page.
    }
  }

  function tell(changed: Partial<OutboxState>) {
    state = { ...state, ...changed };
    for (const listener of listeners) listener();
  }

  const keyOf = (entry: Entry) => `${isUndo(entry) ? "undo" : "rate"} ${entry.id}`;

  /** Dans l'ordre : l'API refait les mêmes calculs que si elles étaient parties tout de suite. */
  async function sendAll(awaited: string | undefined) {
    let waited = state.waiting > 0;
    for (;;) {
      while (held) await held;
      const [entry] = read();
      if (!entry) break;
      onItsWay = send(entry);
      const sent = await onItsWay;
      if (sent.refusal && TRY_AGAIN.includes(sent.refusal.code)) {
        tell({ waiting: countWaiting(read()), recovered: false });
        return;
      }
      const key = keyOf(entry);
      write(read().filter((other) => keyOf(other) !== key));
      if (key === awaited) results.set(key, sent);
      else if (sent.refusal && !isUndo(entry)) tell({ leftOut: state.leftOut + 1 });
      waited ||= key !== awaited;
    }
    tell({ waiting: 0, recovered: waited || state.recovered });
  }

  /** Un envoi à la fois. Rend ce que l'API a répondu pour `awaited`, ou rien s'il attend. */
  async function flush(awaited?: string) {
    while (sending) await sending;
    sending = sendAll(awaited).finally(() => (sending = undefined));
    await sending;
    const sent = awaited && results.get(awaited);
    if (awaited) results.delete(awaited);
    return sent || undefined;
  }

  async function retry() {
    const entries = read();
    if (entries.length === 0) return;
    tell({ waiting: countWaiting(entries) });
    await flush();
  }

  return {
    /** Garde la note, puis essaie de l'envoyer. Sans réponse : elle partira plus tard. */
    deliver(entry: Entry) {
      write([...read(), entry]);
      return flush(keyOf(entry));
    },
    /** Réessaie, s'il reste quelque chose. */
    retry,
    /** Fait `action` sans qu'aucune note parte en même temps, pour ce qui change la session : partie
     * avec l'ancienne, une note serait refusée, donc perdue. Seule celle déjà en route est attendue.
     * Les autres partent ensuite, même après un échec. Ne retient que les notes de cette page. */
    async hold<Result>(action: () => Promise<Result>) {
      while (held) await held;
      let release = () => {};
      held = new Promise((resolve) => (release = resolve));
      try {
        await onItsWay?.catch(() => undefined);
        return await action();
      } finally {
        held = undefined;
        release();
        void retry();
      }
    },
    dismiss: () => tell({ leftOut: 0, recovered: false }),
    subscribe(listener: () => void) {
      listeners.add(listener);
      return () => void listeners.delete(listener);
    },
    state: () => state,
  };
}
