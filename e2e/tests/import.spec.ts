import type { Page } from "@playwright/test";
import { createCards, expect, expectReadable, grade, showAnswer, startLearning, test } from "./app.ts";

const file = (name: string, content: string | Buffer) => ({
  name,
  mimeType: "text/plain",
  buffer: Buffer.from(content),
});

async function choose(page: Page, name: string, content: string | Buffer) {
  await page.getByLabel("Fichier").setInputFiles(file(name, content));
}

test("j'importe un fichier CSV : les lignes valides deviennent des cartes, les autres sont expliquées @CA-26 @SB-importer-un-fichier-csv", async ({
  page,
}) => {
  await page.goto("/decks");
  await page.getByRole("link", { name: "Importer un fichier" }).click();
  await choose(page, "vocabulaire.csv", "la cellule;the cell\nle noyau;the nucleus\nla tige;\n;the root\n");

  await expect(page.getByRole("heading", { name: "Avant l'import" })).toBeFocused();
  await expect(page.getByText("2 cartes à créer")).toBeVisible();
  await expect(page.getByText("1 ligne refusée : verso vide (ligne 3)")).toBeVisible();
  await expect(page.getByLabel("Séparateur")).toHaveValue(";");
  await expectReadable(page);
  await page.getByLabel("Nom").fill("Anglais");
  await page.getByRole("button", { name: "Importer", exact: true }).click();

  await expect(page.getByText("2 cartes créées dans « Anglais ».")).toBeVisible();
  await expect(page.getByText("1 ligne refusée : recto vide (ligne 4)")).toBeVisible();
  await expectReadable(page);
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "Télécharger la liste" }).click();
  expect((await download).suggestedFilename()).toBe("rapport-import.txt");
  await page.getByRole("link", { name: "Ouvrir le deck" }).click();
  await expect(page.getByText("the nucleus")).toBeVisible();
});

test("les lignes d'en-tête proposent le nom et le séparateur, que je peux changer @CA-104", async ({
  page,
}) => {
  await page.goto("/import");
  await choose(page, "a.csv", "#separator:Comma\n#deck:Capitales\n#couleur:bleu\nItalie,Rome;Milan\n");

  await expect(page.getByLabel("Nom")).toHaveValue("Capitales");
  await expect(page.getByLabel("Séparateur")).toHaveValue(",");
  await expect(page.getByText("1 carte à créer")).toBeVisible();
  await expect(page.getByText("1 en-tête inconnu, ignoré (ligne 3)")).toBeVisible();

  await page.getByLabel("Séparateur").selectOption("Point-virgule");
  await expect(page.getByText("Italie,Rome", { exact: true })).toBeVisible();
});

test("un second fichier complète le deck sans toucher au reste @CA-27 @CA-24 @SB-importer-en-plusieurs-fois-dans-le-meme-deck", async ({
  page,
}) => {
  await createCards(page, "Vocabulaire", [["la racine", "the root"]]);
  const deck = page.url();
  await startLearning(page);
  await showAnswer(page).click();
  await grade(page, "Bien").click();
  await expect(page.getByText("1 carte révisée")).toBeVisible();

  await page.goto(deck);
  await page.getByRole("link", { name: "Importer des cartes" }).click();
  await choose(page, "unite-4.csv", "la racine;the root\nla tige;the stem\n");
  await expect(page.getByText("1 carte à créer")).toBeVisible();
  await expect(page.getByText("1 doublon")).toHaveCount(2); // l'explication et la case
  await page.getByRole("button", { name: "Ajouter au deck" }).click();
  await expect(page.getByText("Le deck en compte 2.")).toBeVisible();

  await page.getByRole("button", { name: "Importer un autre fichier ici" }).click();
  await choose(page, "unite-4.csv", "la racine;the root\nla tige;the stem\n");
  await expect(page.getByText("Aucune carte à créer")).toBeVisible();
  await expect(page.getByText("2 doublons : cartes identiques, non reprises")).toBeVisible();
  await expect(page.getByRole("button", { name: "Ajouter au deck" })).toHaveCount(0);

  await page.goto(deck);
  await expect(page.getByText("1 nouvelle, 0 fragile, 1 acquise")).toBeVisible();
});

test("j'importe mes notes de cours en Markdown @CA-92 @SB-importer-un-fichier-markdown", async ({
  page,
}) => {
  await page.goto("/import");
  await choose(page, "cours.md", "# Génétique\nCours du 3 mars\n## Un gène ?\nUn segment d'ADN\n### Exemple\nles yeux\n");

  await expect(page.getByLabel("Nom")).toHaveValue("Génétique");
  await expect(page.getByText("### Exemple")).toBeVisible();
  await expect(page.getByText("1 ligne ignorée : elle n'appartient à aucune carte (ligne 2)")).toBeVisible();
  await page.getByRole("button", { name: "Importer", exact: true }).click();
  await expect(page.getByText("1 carte créée dans « Génétique ».")).toBeVisible();
});

test.describe("refus", () => {
  test.use({ allowedErrors: /422/ });

  test("un fichier trop gros, illisible ou d'un autre format est refusé avec l'explication @CA-93 @SB-fichier-refuse-ou-a-convertir", async ({
    page,
  }) => {
    await page.goto("/import");
    await choose(page, "gros.csv", Buffer.alloc(4_000_001, "a"));
    await expect(page.getByRole("alert").filter({ hasText: "4 Mo au plus" })).toBeVisible();
    await choose(page, "image.csv", Buffer.from(Array.from({ length: 1024 }, (_, i) => i % 256)));
    await expect(page.getByText("n'est pas un texte lisible")).toBeVisible();
    await choose(page, "cours.pdf", "%PDF");
    await expect(page.getByText("Formats acceptés : CSV, TSV et Markdown.")).toBeVisible();

    await choose(page, "excel.csv", Buffer.from("l'été;summer\nla forêt;the forest\n", "latin1"));
    await expect(page.getByText("vérifiez les accents")).toBeVisible();
    await expect(page.getByText("la forêt")).toBeVisible();
  });
});
