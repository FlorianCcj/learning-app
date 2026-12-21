import type { Page } from "@playwright/test";
import { createCards, createDeck, expect, expectReadable, grade, showAnswer, test } from "./app.ts";

const add = (page: Page) =>
  page.getByRole("button", { name: "Ajouter", exact: true }).click();

test("une carte à trous donne une carte à réviser par trou, et son complément attend la réponse @CA-03 @CA-02 @SB-ecrire-une-carte-a-trous-ou-dans-les-deux-sens", async ({
  page,
}) => {
  await createDeck(page, "Biologie");
  await page.getByRole("radio", { name: "À trous" }).check();
  const text = page.getByLabel("Texte");
  await text.fill("La mitochondrie produit l'{{c1::ATP}} dans la {{c2::cellule}}.");
  await text.evaluate((area: HTMLTextAreaElement) => area.setSelectionRange(3, 15));
  await page.getByRole("button", { name: "Créer un trou" }).click();
  await expect(text).toHaveValue(
    "La {{c3::mitochondrie}} produit l'{{c1::ATP}} dans la {{c2::cellule}}.",
  );
  await page.getByLabel("Complément").fill("L'ATP est une réserve d'énergie.");

  await page.getByRole("button", { name: "Aperçu" }).click();
  const preview = page.getByRole("region", { name: "Aperçu" });
  await expect(preview.getByText("3 cartes à réviser")).toBeVisible();
  await expect(preview.locator("mark")).toHaveText(["ATP", "cellule", "mitochondrie"]);
  await expectReadable(page);
  await add(page);

  await page.getByRole("link", { name: "Réviser" }).click();
  await page.getByRole("button", { name: "Apprendre" }).click();
  await page.getByRole("button", { name: "Compris" }).click();
  await expect(page.getByText("1 sur 3")).toBeVisible();
  await expect(page.getByText("La mitochondrie produit l'[…] dans la cellule.")).toBeVisible();
  await expect(page.getByText("réserve d'énergie")).toHaveCount(0);
  await showAnswer(page).click();
  await expect(page.locator("mark")).toHaveText("ATP");
  await expect(page.getByText("réserve d'énergie")).toBeVisible();
  await grade(page, "Bien").click();
  await expect(page.getByText("2 sur 3")).toBeVisible();
});

test("une carte dans les deux sens pose deux questions @CA-03", async ({ page }) => {
  await createDeck(page, "Anglais");
  await page.getByRole("radio", { name: "Dans les deux sens" }).check();
  await page.getByRole("textbox", { name: "Recto" }).fill("la cellule");
  await page.getByRole("textbox", { name: "Verso" }).fill("the cell");
  await add(page);
  await expect(page.getByText("2 nouvelles")).toBeVisible();

  await page.getByRole("link", { name: "Réviser" }).click();
  await page.getByRole("button", { name: "Apprendre" }).click();
  await page.getByRole("button", { name: "Compris" }).click();
  for (const question of ["la cellule", "the cell"]) {
    await expect(page.getByText(question)).toBeVisible();
    await showAnswer(page).click();
    await grade(page, "Bien").click();
  }
  await expect(page.getByText("2 cartes révisées")).toBeVisible();
});

test("changer le type prévient, puis remet à zéro ; une correction mineure garde tout @CA-16", async ({
  page,
}) => {
  await createCards(page, "Biologie", [["Q", "R"]]);
  const deck = page.url();
  await page.getByRole("link", { name: "Réviser" }).click();
  await page.getByRole("button", { name: "Apprendre" }).click();
  await page.getByRole("button", { name: "Compris" }).click();
  await showAnswer(page).click();
  await grade(page, "Bien").click();
  await expect(page.getByText("Session terminée")).toBeVisible();
  await page.goto(deck);

  const edit = async () => {
    await page.getByText("Actions", { exact: true }).click();
    await page.getByRole("button", { name: "Modifier" }).click();
  };
  const dialog = page.getByRole("dialog");
  await edit();
  await expect(dialog.getByText("1 personne repartira de zéro.")).toBeVisible();
  await dialog.getByRole("radio", { name: "Correction mineure" }).check();
  await expect(dialog.getByText("Chacun garde sa progression.")).toBeVisible();
  await dialog.getByRole("textbox", { name: "Recto" }).fill("Q corrigée");
  await expectReadable(page);
  await dialog.getByRole("button", { name: "Enregistrer" }).click();
  await expect(page.getByText("Q corrigée")).toBeVisible();
  await expect(page.getByText("0 nouvelle, 0 fragile, 1 acquise")).toBeVisible();

  await page.reload();
  await edit();
  await dialog.getByRole("radio", { name: "Dans les deux sens" }).check();
  await expect(dialog.getByText("la progression de chacun repartira de zéro")).toBeVisible();
  await dialog.getByRole("button", { name: "Enregistrer" }).click();
  await expect(page.getByText("2 nouvelles, 0 fragile, 0 acquise")).toBeVisible();
});

test("la barre d'outils met en forme, et rien de ce qui est écrit ne s'exécute", async ({
  page,
}) => {
  await createDeck(page, "Mise en forme");
  const front = page.getByRole("textbox", { name: "Recto" });
  await front.fill("noyau");
  await front.selectText();
  await page.getByRole("button", { name: "Gras" }).click();
  await expect(front).toHaveValue("**noyau**");
  const back = page.getByRole("textbox", { name: "Verso" });
  await back.fill("un\ndeux");
  await back.selectText();
  await page.getByRole("button", { name: "Liste" }).click();
  await expect(back).toHaveValue("- un\n- deux");
  await back.press("End");
  await back.pressSequentially("\n<script>window.trapped = 1</script>\n[x](javascript:alert)");

  await page.getByRole("button", { name: "Aperçu" }).click();
  const preview = page.getByRole("region", { name: "Aperçu" });
  await expect(preview.locator("strong")).toHaveText("noyau");
  await expect(preview.getByRole("listitem")).toHaveCount(2);
  expect(await page.evaluate(() => "trapped" in window)).toBe(false);
  expect(await preview.locator("a[href^=javascript]").count()).toBe(0);
});

test("je supprime une carte, puis le deck @SB-supprimer-un-deck", async ({ page }) => {
  await createCards(page, "À jeter", [
    ["Q1", "R1"],
    ["Q2", "R2"],
  ]);
  await page.getByText("Actions", { exact: true }).first().click();
  await page.getByRole("button", { name: "Supprimer", exact: true }).first().click();
  const dialog = page.getByRole("dialog");
  await expect(dialog).toContainText("annuler pendant quelques secondes");
  await expectReadable(page);
  await dialog.getByRole("button", { name: "Annuler" }).click();
  await expect(page.getByText("Q1")).toBeVisible();
  await page.getByRole("button", { name: "Supprimer", exact: true }).first().click();
  await dialog.getByRole("button", { name: "Supprimer" }).click();
  await expect(page.getByText("Q1")).toHaveCount(0);

  await page.getByText("Gérer le deck").click();
  await page.getByRole("button", { name: "Supprimer le deck" }).click();
  await dialog.getByRole("radio", { name: "Tout de suite" }).check();
  await dialog.getByRole("button", { name: "Supprimer le deck" }).click();
  await page.waitForURL("**/decks");
  await expect(page.getByText("À jeter")).toHaveCount(0);
});
