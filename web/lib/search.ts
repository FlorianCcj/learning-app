/** Sans majuscules ni accents : « ecosysteme » trouve « Écosystème ». */
const plain = (text: string) =>
  text
    .normalize("NFD")
    .replace(/\p{Diacritic}/gu, "")
    .toLowerCase();

/** Vrai si chaque mot cherché est dans l'un des textes. */
export function matches(query: string, texts: readonly string[]): boolean {
  const all = plain(texts.join("\n"));
  return plain(query)
    .split(/\s+/)
    .every((word) => all.includes(word));
}
