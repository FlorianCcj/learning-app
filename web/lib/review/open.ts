import { attempt } from "@/lib/api/refusal";
import { browserApi } from "@/lib/api/browser";
import type { Choice, Source } from "./types";

/** Les cartes d'une source. Sans `size`, toutes. */
export function openReview({ deckId, labelId }: Source, query: Choice) {
  if (deckId) {
    const path = { deck_id: deckId };
    return attempt(browserApi.GET("/api/decks/{deck_id}/review", { params: { path, query } }));
  }
  if (labelId) {
    const path = { label_id: labelId };
    return attempt(browserApi.GET("/api/labels/{label_id}/review", { params: { path, query } }));
  }
  return attempt(browserApi.GET("/api/review", { params: { query } }));
}

/** Où revenir après la session. */
export const sourcePage = ({ deckId, labelId }: Source) =>
  deckId ? `/decks/${deckId}` : labelId ? `/labels/${labelId}` : "/review";
