import type { Page } from "@playwright/test";
import { createCards, createDeck, expect, expectReadable, share, showAnswer, signIn, someoneElse, test } from "./app.ts";

const row = (page: Page, text: string) => page.getByRole("listitem").filter({ hasText: text });

async function choose(page: Page, ...texts: string[]) {
  await page.getByRole("button", { name: "Choisir des cartes" }).click();
  for (const text of texts) await row(page, text).getByLabel("Choisir cette carte").check();
}

/** Une carte déjà vue par une autre personne. */
async function reviewed(page: Page, deck: string) {
  await page.goto(deck);
  await page.getByRole("link", { name: "Bachoter" }).click();
  // La première session commence par une explication.
  await page.getByRole("button", { name: "Compris" }).click();
  await showAnswer(page).click();
  await page.getByRole("button", { name: /Bien/ }).click();
  await expect(page.getByText("Session terminée")).toBeVisible();
}

test("je corrige plusieurs cartes et l'app dit qui repart de zéro @CA-15 @CA-74 @SB-modifier-une-carte-que-d-autres-revisent", async ({
  page,
  browser,
}) => {
  await signIn(page);
  const friend = await someoneElse(browser);
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  const deck = page.url();
  await page.getByRole("link", { name: "Partager" }).click();
  await share(page, friend.pseudonym);
  await reviewed(friend.page, deck);
  await friend.page.goto(deck);
  await expect(friend.page.getByText("0 nouvelle,")).toBeVisible();

  await page.goto(deck);
  await choose(page, "ADN");
  await page.getByRole("button", { name: "Corriger" }).click();
  const dialog = page.getByRole("dialog");
  await expect(dialog.getByText("Aucune carte modifiée")).toBeVisible();
  await expect(dialog.getByLabel("Changement de sens")).toBeChecked();
  await dialog.getByLabel("Verso").fill("le noyau");
  await expect(dialog.getByText("1 personne repartira de zéro.")).toBeVisible();
  await dialog.getByRole("group", { name: "Pour cette carte" }).getByLabel("Correction mineure").check();
  await expect(dialog.getByText("Chacun garde sa progression.")).toBeVisible();
  await expectReadable(page);
  await dialog.getByRole("button", { name: "Enregistrer la carte" }).click();
  await expect(page.getByText("1 carte corrigée.")).toBeVisible();
  await expect(page.getByText("le noyau")).toBeVisible();
  await friend.page.reload();
  await expect(friend.page.getByText("le noyau")).toBeVisible();
  await expect(friend.page.getByText("0 nouvelle,")).toBeVisible();

  await row(page, "ADN").getByLabel("Choisir cette carte").check();
  await page.getByRole("button", { name: "Corriger" }).click();
  await dialog.getByLabel("Verso").fill("la mitochondrie");
  await dialog.getByRole("button", { name: "Enregistrer la carte" }).click();
  // Le texte est aussi dans le champ : la fenêtre doit d'abord se fermer.
  await expect(dialog).toBeHidden();
  await expect(page.getByText("la mitochondrie")).toBeVisible();
  await friend.page.reload();
  await expect(friend.page.getByText("1 nouvelle,")).toBeVisible();
  await friend.leave();
});

test("je cherche, je supprime, j'annule, puis je déplace @CA-69 @CA-70 @SB-gerer-les-cartes-d-un-deck", async ({
  page,
}) => {
  await createDeck(page, "Génétique");
  await createCards(page, "Biologie", [
    ["Écosystème", "milieu"],
    ["ADN", "noyau"],
    ["ARN", "messager"],
  ]);
  await page.getByLabel("Chercher dans les cartes").fill("ecosysteme");
  await expect(page.getByText("1 carte trouvée.")).toBeVisible();
  await expect(row(page, "ADN")).toBeHidden();
  await page.getByLabel("Chercher dans les cartes").fill("n");
  await page.getByLabel("À réviser").check();
  await expect(page.getByText("Aucune carte trouvée.")).toBeVisible();
  await page.getByLabel("Nouvelles", { exact: true }).check();
  await page.getByRole("button", { name: "Choisir des cartes" }).click();
  await page.getByRole("button", { name: "Tout choisir" }).click();
  await expect(page.getByText("2 cartes choisies")).toBeVisible();
  await expectReadable(page);

  await page.getByRole("button", { name: "Supprimer", exact: true }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Supprimer" }).click();
  await expect(page.getByText("2 cartes supprimées.")).toBeVisible();
  await expect(row(page, "ADN")).toBeHidden();
  await expectReadable(page);
  await page.getByRole("button", { name: "Annuler la suppression" }).click();
  await expect(page.getByText("2 cartes remises.")).toBeVisible();
  await row(page, "ADN").getByLabel("Choisir cette carte").check();

  await page.getByRole("button", { name: "Déplacer vers…" }).click();
  await page.getByRole("dialog").getByLabel("Deck").selectOption("Génétique");
  await expectReadable(page);
  await page.getByRole("dialog").getByRole("button", { name: "Déplacer" }).click();
  await expect(page.getByText("1 carte déplacée.")).toBeVisible();
  await expect(row(page, "ADN")).toBeHidden();
  await page.goto("/decks");
  await page.getByRole("link", { name: "Génétique" }).click();
  await expect(page.getByText("ADN")).toBeVisible();
});

test("une carte que je ne peux pas supprimer est gardée, avec la raison @CA-69", async ({
  page,
  browser,
}) => {
  await signIn(page);
  const friend = await someoneElse(browser);
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  const deck = page.url();
  await page.getByRole("link", { name: "Partager" }).click();
  await share(page, friend.pseudonym, "Édition");
  await friend.page.goto(deck);
  await choose(friend.page, "ADN");
  await expect(friend.page.getByRole("button", { name: "Déplacer vers…" })).toBeHidden();
  await friend.page.getByRole("button", { name: "Supprimer", exact: true }).click();
  await friend.page.getByRole("dialog").getByRole("button", { name: "Supprimer" }).click();
  await expect(friend.page.getByText(/1 carte laissée telle quelle. Seules la personne/)).toBeVisible();
  await expect(friend.page.getByText("ADN")).toBeVisible();
  await friend.leave();
});
