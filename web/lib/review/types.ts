import type { components } from "@/lib/api/schema";

export type Review = components["schemas"]["ReviewAnswer"];
export type ReviewCard = components["schemas"]["ReviewCardAnswer"];
export type Grade = components["schemas"]["GradeName"];
export type Mode = components["schemas"]["Mode"];

/** Dans l'ordre des touches 1 à 4 (D-57). */
export const GRADES = ["again", "hard", "good", "easy"] as const satisfies readonly Grade[];

/** Au-delà de la première, on choisit la taille de la session (D-93). */
export const SIZES = [20, 50] as const;
/** Le plus que l'API accepte en une fois. */
export const MAX_SIZE = 1000;
