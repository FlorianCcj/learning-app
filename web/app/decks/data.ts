import { notFound } from "next/navigation";
import { cache } from "react";
import type { Target } from "@/components/access/types";
import { personApi } from "@/lib/api/person";
import { toRefusal } from "@/lib/api/refusal";
import { openSource } from "@/lib/review/open";
import { SIZES, type Choice, type Mode, type Source } from "@/lib/review/types";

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

export const getCard = cache(async (card_id: string) => {
  const { data, response } = await (
    await personApi()
  ).GET("/api/cards/{card_id}", { params: { path: { card_id } } });
  if (NO_DECK.includes(response.status)) notFound();
  if (!data) throw new Error(`GET /api/cards/{card_id}: ${response.status}`);
  return data;
});

/** Les cartes qu'on m'a partagées une à une. */
export async function getSharedCards() {
  const { data, response } = await (await personApi()).GET("/api/shared-cards");
  if (!data) throw new Error(`GET /api/shared-cards: ${response.status}`);
  return data;
}

export async function getCards(deck_id: string) {
  const { data, response } = await (
    await personApi()
  ).GET("/api/decks/{deck_id}/cards", { params: { path: { deck_id } } });
  if (NO_DECK.includes(response.status)) notFound();
  if (!data) throw new Error(`GET /api/decks/{deck_id}/cards: ${response.status}`);
  return data;
}

/** Les cartes d'une source, et où j'en suis. */
export async function getReview(source: Source, query: Choice) {
  const { data, response } = await openSource(await personApi(), source, query);
  if (NO_DECK.includes(response.status)) notFound();
  if (!data) throw new Error(`GET review: ${response.status}`);
  return data;
}

export async function getExams() {
  const { data, response } = await (await personApi()).GET("/api/exams");
  if (!data) throw new Error(`GET /api/exams: ${response.status}`);
  return data;
}

export const getExam = cache(async (exam_id: string) => {
  const { data, response } = await (
    await personApi()
  ).GET("/api/exams/{exam_id}", { params: { path: { exam_id } } });
  if (NO_DECK.includes(response.status)) notFound();
  if (!data) throw new Error(`GET /api/exams/{exam_id}: ${response.status}`);
  return data;
});

export async function getLabels() {
  const { data, response } = await (await personApi()).GET("/api/labels");
  if (!data) throw new Error(`GET /api/labels: ${response.status}`);
  return data;
}

export async function getFolders() {
  const { data, response } = await (await personApi()).GET("/api/folders");
  if (!data) throw new Error(`GET /api/folders: ${response.status}`);
  return data;
}

export const getLabel = cache(async (label_id: string) => {
  const { data, response } = await (
    await personApi()
  ).GET("/api/labels/{label_id}", { params: { path: { label_id } } });
  if (NO_DECK.includes(response.status)) notFound();
  if (!data) throw new Error(`GET /api/labels/{label_id}: ${response.status}`);
  return data;
});

/** Mes étiquettes sur un deck et sur ses cartes. */
export async function getDeckLabels(deck_id: string) {
  const { data, response } = await (
    await personApi()
  ).GET("/api/decks/{deck_id}/labels", { params: { path: { deck_id } } });
  if (NO_DECK.includes(response.status)) notFound();
  if (!data) throw new Error(`GET /api/decks/{deck_id}/labels: ${response.status}`);
  return data;
}

export async function getOverview() {
  const { data, response } = await (await personApi()).GET("/api/review/decks");
  if (!data) throw new Error(`GET /api/review/decks: ${response.status}`);
  return data;
}

/** Le mode demandé dans l'adresse. Bachoter charge toutes les cartes ; sinon, de quoi choisir. */
export function readChoice(mode: string | string[] | undefined) {
  const asked: Mode = mode === "learn" || mode === "cram" ? mode : "due";
  const query: Choice = asked === "cram" ? { mode: "cram" } : { mode: "due", size: SIZES[0] };
  return { mode: asked, query };
}

/** Les réglages de l'instance que le site montre. */
export async function getInstance() {
  const { data, response } = await (await personApi()).GET("/api/instance");
  if (!data) throw new Error(`GET /api/instance: ${response.status}`);
  return data;
}

export async function getTrash() {
  const { data, response } = await (await personApi()).GET("/api/decks/trash");
  if (!data) throw new Error(`GET /api/decks/trash: ${response.status}`);
  return data;
}

/** Qui je suis pour l'app : un compte, une session sans compte, ou encore personne. */
export const getMe = cache(async () => {
  const { data, response } = await (await personApi()).GET("/api/me");
  if (!data) throw new Error(`GET /api/me: ${response.status}`);
  return data;
});

/** Qui a accès à un objet que je gère. Sinon, la page n'existe pas pour moi. */
export async function getReadingLinks({ kind, id }: Target) {
  const { data, response } = await (
    await personApi()
  ).GET("/api/accesses/{kind}/{target_id}/links", {
    params: { path: { kind, target_id: id } },
  });
  if (!data) throw new Error(`GET /api/accesses/links: ${response.status}`);
  return data;
}

export async function getAccesses({ kind, id }: Target) {
  const { data, response } = await (
    await personApi()
  ).GET("/api/accesses/{kind}/{target_id}", { params: { path: { kind, target_id: id } } });
  if ([403, ...NO_DECK].includes(response.status)) notFound();
  if (!data) throw new Error(`GET /api/accesses: ${response.status}`);
  return data;
}

export async function getKnownPersons() {
  const { data, response } = await (await personApi()).GET("/api/known-persons");
  if (!data) throw new Error(`GET /api/known-persons: ${response.status}`);
  return data;
}

export async function getGroups() {
  const { data, response } = await (await personApi()).GET("/api/groups");
  if (!data) throw new Error(`GET /api/groups: ${response.status}`);
  return data;
}

export async function getGroupInvitations() {
  const { data, response } = await (await personApi()).GET("/api/group-invitations");
  if (!data) throw new Error(`GET /api/group-invitations: ${response.status}`);
  return data;
}

export const getGroup = cache(async (group_id: string) => {
  const { data, response } = await (
    await personApi()
  ).GET("/api/groups/{group_id}", { params: { path: { group_id } } });
  if (NO_DECK.includes(response.status)) notFound();
  if (!data) throw new Error(`GET /api/groups/{group_id}: ${response.status}`);
  return data;
});

export async function getGroupLinks(group_id: string) {
  const { data, response } = await (
    await personApi()
  ).GET("/api/groups/{group_id}/links", { params: { path: { group_id } } });
  if (!data) throw new Error(`GET /api/groups/{group_id}/links: ${response.status}`);
  return data;
}

export type TrackingFilter = {
  text?: string;
  deck_id?: string;
  added?: boolean;
  known_below?: number;
};

export async function getTracking(group_id: string, query: TrackingFilter) {
  const { data, response } = await (
    await personApi()
  ).GET("/api/groups/{group_id}/tracking", { params: { path: { group_id }, query } });
  if ([403, ...NO_DECK].includes(response.status)) notFound();
  if (!data) throw new Error(`GET /api/groups/{group_id}/tracking: ${response.status}`);
  return data;
}

export async function getStudentWeeks(group_id: string, membership_id: string) {
  const { data, response } = await (
    await personApi()
  ).GET("/api/groups/{group_id}/tracking/{membership_id}/weeks", {
    params: { path: { group_id, membership_id } },
  });
  if ([403, ...NO_DECK].includes(response.status)) notFound();
  if (!data) throw new Error(`GET weeks: ${response.status}`);
  return data;
}

export async function getMyLine(group_id: string) {
  const { data, response } = await (
    await personApi()
  ).GET("/api/groups/{group_id}/tracking/me", { params: { path: { group_id } } });
  if (!data) throw new Error(`GET /api/groups/{group_id}/tracking/me: ${response.status}`);
  return data.line;
}

export type CatalogFilter = { text?: string; tags?: string[]; language?: string };

/** Une recherche refusée, trop longue par exemple, se dit dans la page : elle se corrige. */
export async function getCatalog(query: CatalogFilter) {
  const { data, error, response } = await (
    await personApi()
  ).GET("/api/catalog", { params: { query } });
  if (response.status === 422) return { refusal: toRefusal(error, response.status) };
  if (!data) throw new Error(`GET /api/catalog: ${response.status}`);
  return { found: data };
}

export async function getPublication(deck_id: string) {
  const { data, response } = await (
    await personApi()
  ).GET("/api/decks/{deck_id}/publication", { params: { path: { deck_id } } });
  if (NO_DECK.includes(response.status)) notFound();
  if (!data) throw new Error(`GET /api/decks/{deck_id}/publication: ${response.status}`);
  return data;
}

export async function getMyReports() {
  const { data, response } = await (await personApi()).GET("/api/me/reports");
  if (!data) throw new Error(`GET /api/me/reports: ${response.status}`);
  return data;
}

export async function getRemoval(deck_id: string) {
  const { data, response } = await (
    await personApi()
  ).GET("/api/decks/{deck_id}/removal", { params: { path: { deck_id } } });
  if (NO_DECK.includes(response.status)) return null;
  if (!data) throw new Error(`GET /api/decks/{deck_id}/removal: ${response.status}`);
  return data.removal;
}

/** Administrateurs seulement : 403 pour les autres, qui voient une page introuvable. */
export async function getModeration() {
  const api = await personApi();
  const [reports, removals] = await Promise.all([
    api.GET("/api/moderation/reports", { params: { query: { open_only: true } } }),
    api.GET("/api/moderation/removals"),
  ]);
  if (reports.response.status === 403 || reports.response.status === 401) notFound();
  if (!reports.data || !removals.data)
    throw new Error(`GET /api/moderation: ${reports.response.status}`);
  return { reports: reports.data, removals: removals.data };
}

export async function getTransfer(kind: "deck" | "card" | "label", target_id: string) {
  const { data, response } = await (
    await personApi()
  ).GET("/api/transfers/{kind}/{target_id}", { params: { path: { kind, target_id } } });
  if (!data) throw new Error(`GET /api/transfers: ${response.status}`);
  return data.transfer;
}

export async function getMyTransfers() {
  const { data, response } = await (await personApi()).GET("/api/me/transfers");
  if (!data) throw new Error(`GET /api/me/transfers: ${response.status}`);
  return data;
}

export async function getDeletionPreview() {
  const { data, response } = await (await personApi()).GET("/api/me/deletion");
  if (!data) throw new Error(`GET /api/me/deletion: ${response.status}`);
  return data;
}
