import { readFileSync } from "node:fs";
import { expect, expectReadable, test } from "./app.ts";

// Écrit par `uv run python -m tests.anki_files ../e2e/fixtures/langues.apkg`, depuis api/.
const LANGUES = readFileSync(new URL("../fixtures/langues.apkg", import.meta.url));

test("sans compte, j'importe un deck Anki : un deck par sous-deck, sans images ni sons @CA-28 @CA-54 @CA-02", async ({
  page,
}) => {
  await page.goto("/import");
  await page
    .getByLabel("Fichier")
    .setInputFiles({
      name: "langues.apkg",
      mimeType: "application/octet-stream",
      buffer: LANGUES,
    });
  await expect(page.getByRole("heading", { name: "Rapport d'import" })).toBeFocused();
  await expect(page.getByText("3 cartes créées, dans 2 nouveaux decks.")).toBeVisible();
  await expect(page.getByText("1 ligne refusée : recto vide")).toBeVisible();
  await expect(page.getByText("1 note sans ses images ni ses sons")).toBeVisible();
  await expectReadable(page);
  await page.getByRole("link", { name: "Langues::Allemand" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Langues::Allemand");
  await expect(page.getByText("Hund", { exact: true })).toBeVisible();
  await page.goto("/decks");
  await page.getByRole("link", { name: "Langues", exact: true }).click();
  await expect(page.getByText("Depuis 1990")).toBeVisible();
});

test.describe("refus", () => {
  test.use({ allowedErrors: /status of 422/ });

  test("une sauvegarde complète d'Anki est refusée avec une explication @CA-28", async ({
    page,
  }) => {
    await page.goto("/import");
    await page
      .getByLabel("Fichier")
      .setInputFiles({
        name: "tout.colpkg",
        mimeType: "application/octet-stream",
        buffer: LANGUES,
      });
    await expect(
      page.getByText("C'est une sauvegarde complète d'Anki (.colpkg)."),
    ).toBeVisible();
  });
});
