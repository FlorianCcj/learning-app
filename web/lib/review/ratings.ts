import { browserApi } from "@/lib/api/browser";
import { attempt } from "@/lib/api/refusal";
import { createOutbox } from "./outbox";

/** Au-delà, le réseau est considéré comme coupé. La note peut repartir sans être comptée deux fois. */
const PATIENCE_MS = 8_000;

/** Les notes de cet appareil. */
export const ratings = createOutbox(
  () => window.localStorage,
  (entry) => {
    const signal = AbortSignal.timeout(PATIENCE_MS);
    if ("undo" in entry) {
      const params = { path: { rating_id: entry.id } };
      return attempt(browserApi.DELETE("/api/ratings/{rating_id}", { params, signal }));
    }
    const { at, ...rating } = entry;
    const age_seconds = Math.max(0, Math.round((Date.now() - at) / 1000));
    return attempt(browserApi.POST("/api/ratings", { body: { ...rating, age_seconds }, signal }));
  },
);
