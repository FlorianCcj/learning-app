import type { components } from "@/lib/api/schema";

export type Preview = components["schemas"]["PreviewAnswer"];
export type Report = components["schemas"]["ReportAnswer"];
export type Note = components["schemas"]["NoteAnswer"];

/** Ce que le fichier contient et qui n'est pas devenu une carte, motif par motif. */
export function byReason(notes: readonly Note[]) {
  const groups = new Map<Note["reason"], Note[]>();
  for (const note of notes) groups.set(note.reason, [...(groups.get(note.reason) ?? []), note]);
  return [...groups].map(([reason, notes]) => ({ reason, notes }));
}

/** Les premières lignes, pour un message qui reste court. */
export const firstLines = (notes: readonly Note[], most = 10) =>
  notes
    .slice(0, most)
    .map(({ line }) => line)
    .join(", ") + (notes.length > most ? "…" : "");
export type AnkiReport = components["schemas"]["AnkiReportAnswer"];
