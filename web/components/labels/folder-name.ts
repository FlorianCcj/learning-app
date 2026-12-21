type Named = { name: string; creator?: string | null };
type Texts = (key: "of", values: { creator: string; name: string }) => string;

/** Le pseudonyme de son créateur distingue un dossier d'une étiquette du même nom (D-60). */
export function folderName(t: Texts, { name, creator }: Named) {
  return creator ? t("of", { creator: `@${creator}`, name }) : name;
}
