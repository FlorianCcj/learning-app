import { attempt } from "@/lib/api/refusal";
import { browserApi } from "@/lib/api/browser";
import type { Mode } from "./types";

/** Les cartes d'un deck, ou de tous mes decks. Sans `size`, toutes. */
export const openReview = (deckId: string | null, query: { mode: Mode; size?: number }) =>
  attempt(
    deckId
      ? browserApi.GET("/api/decks/{deck_id}/review", {
          params: { path: { deck_id: deckId }, query },
        })
      : browserApi.GET("/api/review", { params: { query } }),
  );
