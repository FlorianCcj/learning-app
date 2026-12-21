import type { components } from "@/lib/api/schema";

type Type = components["schemas"]["NotificationType"];

/** Dans l'ordre des réglages (D-79). `satisfies` refuse un type que l'API ne connaît pas. */
export const NOTIFICATION_TYPES = [
  "share",
  "access_lost",
  "deck_deleted",
  "deck_private",
  "group_invitation",
  "card_for_all",
  "deck_published",
  "report",
  "card_error",
  "transfer",
  "catalog_removal",
  "class_tracking",
] as const satisfies readonly Type[];
