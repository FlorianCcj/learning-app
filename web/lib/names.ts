/** Des noms séparés par des virgules : un nom peut contenir une espace. */
export const splitNames = (text: string) =>
  text
    .split(",")
    .map((name) => name.trim())
    .filter(Boolean);
