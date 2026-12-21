import { notFound } from "next/navigation";
import { cache } from "react";
import { personApi } from "@/lib/api/person";

/** Réponses où il n'y a pas de deck à montrer : il n'existe pas, il est à quelqu'un d'autre, ou
 * l'adresse n'en désigne aucun. L'API ne dit pas lequel, la page non plus. */
const NO_DECK = [404, 422];

export async function getDecks() {
  const { data, response } = await (await personApi()).GET("/api/decks");
  if (!data) throw new Error(`GET /api/decks: ${response.status}`);
  return data;
}

/** Un seul appel par page, même si son titre et son contenu le demandent. */
export const getDeck = cache(async (deck_id: string) => {
  const { data, response } = await (
    await personApi()
  ).GET("/api/decks/{deck_id}", { params: { path: { deck_id } } });
  if (NO_DECK.includes(response.status)) notFound();
  if (!data) throw new Error(`GET /api/decks/{deck_id}: ${response.status}`);
  return data;
});

export async function getCards(deck_id: string) {
  const { data, response } = await (
    await personApi()
  ).GET("/api/decks/{deck_id}/cards", { params: { path: { deck_id } } });
  if (NO_DECK.includes(response.status)) notFound();
  if (!data) throw new Error(`GET /api/decks/{deck_id}/cards: ${response.status}`);
  return data;
}

export async function getReview(deck_id: string) {
  const { data, response } = await (
    await personApi()
  ).GET("/api/decks/{deck_id}/review", { params: { path: { deck_id } } });
  if (NO_DECK.includes(response.status)) notFound();
  if (!data) throw new Error(`GET /api/decks/{deck_id}/review: ${response.status}`);
  return data;
}
