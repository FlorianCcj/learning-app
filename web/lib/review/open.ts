import { attempt } from "@/lib/api/refusal";
import { browserApi } from "@/lib/api/browser";
import type { Choice, Source } from "./types";

type Api = Pick<typeof browserApi, "GET">;

/** Les cartes d'une source. Sans `size`, toutes. Le serveur et le navigateur s'en servent. */
export function openSource(
  api: Api,
  { deckId, labelId, examId, sharedCards }: Source,
  query: Choice,
) {
  if (deckId) {
    return api.GET("/api/decks/{deck_id}/review", { params: { path: { deck_id: deckId }, query } });
  }
  if (labelId) {
    const path = { label_id: labelId };
    return api.GET("/api/labels/{label_id}/review", { params: { path, query } });
  }
  if (examId) {
    const params = { path: { exam_id: examId }, query: { size: query.size } };
    return api.GET("/api/exams/{exam_id}/review", { params });
  }
  if (sharedCards) return api.GET("/api/shared-cards/review", { params: { query } });
  return api.GET("/api/review", { params: { query } });
}

export const openReview = (source: Source, query: Choice) =>
  attempt(openSource(browserApi, source, query));

/** Où revenir après la session. */
export function sourcePage({ deckId, labelId, examId, sharedCards }: Source) {
  if (deckId) return `/decks/${deckId}`;
  if (labelId) return `/labels/${labelId}`;
  if (sharedCards) return "/shared-cards";
  return examId ? `/exams/${examId}` : "/review";
}
