import type { Page } from "@playwright/test";
import { createCards, expect, test } from "./app.ts";

const RESTORE = "**/api/selection/restore";

const row = (page: Page, text: string) => page.getByRole("listitem").filter({ hasText: text });
const undo = (page: Page) => page.getByRole("button", { name: "Annuler la suppression" });
const alert = (page: Page) => page.getByRole("main").getByRole("alert");

/** Trois cartes, dont il reste toujours une : un deck vide n'affiche plus la liste. */
async function openDeck(page: Page) {
  await createCards(page, "Biologie", [
    ["ADN", "noyau"],
    ["ARN", "messager"],
    ["Ribosome", "protéines"],
  ]);
  await page.getByRole("button", { name: "Choisir des cartes" }).click();
}

/** Supprime une carte. Rend le délai d'annulation donné par l'API, en secondes. */
async function deleteCard(page: Page, text: string): Promise<number> {
  await row(page, text).getByLabel("Choisir cette carte").check();
  await page.getByRole("button", { name: "Supprimer", exact: true }).click();
  const answer = page.waitForResponse("**/api/selection/delete");
  await page.getByRole("dialog").getByRole("button", { name: "Supprimer" }).click();
  const { undo_seconds } = await (await answer).json();
  await expect(row(page, text)).toBeHidden();
  return undo_seconds;
}

test("M1, M3 — pendant une annulation, une autre suppression s'annule aussi, et garde son bouton et son délai", async ({
  page,
}) => {
  await page.clock.install();
  await openDeck(page);
  await deleteCard(page, "ADN");
  // Seule la première demande attend sa réponse.
  let release = () => {};
  const released = new Promise<void>((resolve) => (release = resolve));
  let sent = 0;
  await page.route(RESTORE, async (route) => {
    sent += 1;
    if (sent === 1) await released;
    await route.continue();
  });
  await undo(page).click();
  await expect.poll(() => sent).toBe(1);

  // M1 : la seconde annulation n'attend pas la première.
  await deleteCard(page, "ARN");
  await undo(page).click();
  await expect(row(page, "ARN")).toBeVisible();
  await expect(row(page, "ADN")).toBeHidden();

  // M3 : la première aboutit alors qu'une autre suppression a son bouton.
  const undoSeconds = await deleteCard(page, "ARN");
  release();
  await expect(row(page, "ADN")).toBeVisible();
  await expect(row(page, "ARN")).toBeHidden();
  await expect(undo(page)).toBeVisible();
  await undo(page).click();
  await expect(row(page, "ARN")).toBeVisible();
  expect(sent).toBe(3);

  // Le délai aussi est gardé : sans clic, le bouton part.
  let releaseLast = () => {};
  const lastReleased = new Promise<void>((resolve) => (releaseLast = resolve));
  await page.unroute(RESTORE);
  await page.route(RESTORE, async (route) => {
    await lastReleased;
    await route.continue();
  });
  await deleteCard(page, "ADN");
  await undo(page).click();
  await deleteCard(page, "ARN");
  releaseLast();
  await expect(row(page, "ADN")).toBeVisible();
  await expect(undo(page)).toBeVisible();
  await page.clock.fastForward(undoSeconds * 1000);
  await expect(undo(page)).toBeHidden();
  await expect(row(page, "ARN")).toBeHidden();
});

test.describe("le réseau est coupé", () => {
  test.use({ allowedErrors: /ERR_FAILED/ });

  test("M2 — après un échec, une action faite sur des cartes retire l'erreur et le bouton ; une action refusée, non", async ({
    page,
  }) => {
    await openDeck(page);
    await page.route(RESTORE, (route) => route.abort());
    await deleteCard(page, "ADN");
    await undo(page).click();
    await expect(alert(page)).toContainText("network");

    // Des étiquettes sur les cartes choisies : d'abord refusées, puis posées.
    const LABEL = "**/api/selection/label";
    await page.route(LABEL, (route) => route.abort());
    await row(page, "ARN").getByLabel("Choisir cette carte").check();
    await page.locator("section").getByRole("button", { name: "Étiquettes" }).click();
    const dialog = page.getByRole("dialog");
    await dialog.getByLabel("Nouvelles étiquettes").fill("à revoir");
    await dialog.getByRole("button", { name: "Enregistrer" }).click();
    await expect(dialog.getByRole("alert")).toContainText("network");
    await dialog.getByRole("button", { name: "Annuler" }).click();
    await expect(dialog).toBeHidden();
    await expect(alert(page)).toContainText("network");
    await expect(undo(page)).toBeVisible();

    await page.unroute(LABEL);
    await page.locator("section").getByRole("button", { name: "Étiquettes" }).click();
    await dialog.getByLabel("Nouvelles étiquettes").fill("à revoir");
    await dialog.getByRole("button", { name: "Enregistrer" }).click();
    await expect(row(page, "ARN")).toContainText("à revoir");
    await expect(alert(page)).toHaveCount(0);
    await expect(undo(page)).toBeHidden();

    // Le menu d'une carte.
    await deleteCard(page, "ARN");
    await undo(page).click();
    await expect(alert(page)).toContainText("network");
    await page.getByRole("button", { name: "Terminer" }).click();
    await row(page, "Ribosome").getByText("Actions").click();
    await row(page, "Ribosome").getByRole("button", { name: "Suspendre", exact: true }).click();
    await expect(row(page, "Ribosome")).toContainText("Suspendue");
    await expect(alert(page)).toHaveCount(0);
    await expect(undo(page)).toBeHidden();
  });
});
