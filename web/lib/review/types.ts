import type { components } from "@/lib/api/schema";

export type Review = components["schemas"]["ReviewAnswer"] &
  Partial<Pick<components["schemas"]["ExamReviewAnswer"], "brought_back_after">>;
type CardFromApi = components["schemas"]["ReviewCardAnswer"];
/** Sans `returns`, l'app ne sait pas quand la carte reviendra : la note n'est pas encore partie. */
export type ReviewCard = Omit<CardFromApi, "returns"> & Partial<Pick<CardFromApi, "returns">>;
export type Grade = components["schemas"]["GradeName"];
export type Mode = components["schemas"]["Mode"];

/** Dans l'ordre des touches 1 à 4 (D-57). */
export const GRADES = ["again", "hard", "good", "easy"] as const satisfies readonly Grade[];

/** Au-delà de la première, on choisit la taille de la session (D-93). */
export const SIZES = [20, 50] as const;
/** Le plus que l'API accepte en une fois. */
export const MAX_SIZE = 1000;

export type Choice = { mode: Mode; size?: number };

/** Ce que l'on révise : un deck, une étiquette, un examen, les cartes partagées une à une, ou tout. */
export type Source = {
  deckId?: string;
  labelId?: string;
  examId?: string;
  sharedCards?: true;
};
