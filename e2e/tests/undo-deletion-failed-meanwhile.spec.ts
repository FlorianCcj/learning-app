import type { Page, Route } from "@playwright/test";
import { createCards, expect, test } from "./app.ts";

const RESTORE = "**/api/selection/restore";

const row = (page: Page, text: string) => page.getByRole("listitem").filter({ hasText: text });
const undo = (page: Page) => page.getByRole("button", { name: "Annuler la suppression" });
const retry = (page: Page) => page.getByRole("button", { name: "Réessayer" });
const alert = (page: Page) => page.getByRole("main").getByRole("alert");
const now = (page: Page) => page.evaluate(() => Date.now());

/** Supprime une carte par son menu. Rend le délai d'annulation donné par l'API, en millisecondes. */
async function deleteCard(page: Page, text: string): Promise<number> {
  await row(page, text).getByText("Actions").click();
  await row(page, text).getByRole("button", { name: "Supprimer", exact: true }).click();
  const answer = page.waitForResponse("**/api/selection/delete");
  await page.getByRole("dialog").getByRole("button", { name: "Supprimer" }).click();
  const { undo_seconds } = await (await answer).json();
  await expect(row(page, text)).toBeHidden();
  return undo_seconds * 1000;
}

/** Un deck de deux cartes. « ADN » est supprimée et son annulation attend sa réponse, puis « ARN »
 * est supprimée : le deck est vide, et le bouton est celui d'« ARN ».
 * `fail` donne sa réponse à la demande d'« ADN » ; les demandes suivantes vont à l'API. */
async function deleteTwoCards(page: Page, answer: (route: Route) => Promise<void>) {
  await createCards(page, "Biologie", [
    ["ADN", "noyau"],
    ["ARN", "messager"],
  ]);
  await deleteCard(page, "ADN");

  let fail = () => {};
  const failed = new Promise<void>((resolve) => (fail = resolve));
  const held = async (route: Route) => {
    await failed;
    await answer(route);
  };
  await page.route(RESTORE, held, { times: 1 });
  const sent = page.waitForRequest(RESTORE);
  await undo(page).click();
  await sent;

  const before = await now(page);
  const delay = await deleteCard(page, "ARN");
  await expect(page.getByText("Aucune carte", { exact: true })).toBeVisible();
  await expect(undo(page)).toBeVisible();
  // À l'heure de la page, le délai d'« ARN » commence entre `before` et `after`.
  return { fail, delay, before, after: await now(page) };
}

test.describe("la demande échoue", () => {
  test.use({ allowedErrors: /ERR_FAILED|status of 429/ });

  test("AC1 — l'annulation d'une carte échoue pendant qu'une autre a son bouton : l'échec s'affiche tout de suite, l'autre garde son bouton et son délai, « Réessayer » remet la carte", async ({
    page,
  }) => {
    await page.clock.install();
    const { fail, delay, before, after } = await deleteTwoCards(page, (route) => route.abort());
    const deleted = page.getByText("1 carte supprimée.");

    // L'horloge de la page s'arrête au milieu du délai : l'échec n'attend pas la fin.
    await page.clock.pauseAt(before + delay / 2);
    fail();
    await expect(alert(page)).toContainText("network");
    await expect(retry(page)).toBeVisible();
    await expect(deleted).toBeVisible();
    await expect(undo(page)).toBeVisible();

    // Un nouvel essai échoue aussi, sans toucher à « ARN ». Son code est différent : le voir montre
    // que la réponse est arrivée à l'écran.
    await page.route(
      RESTORE,
      (route) => route.fulfill({ status: 429, json: { detail: "too_many_requests" } }),
      { times: 1 },
    );
    await retry(page).click();
    await expect(alert(page)).toContainText("too_many_requests");
    await expect(retry(page)).toBeVisible();
    await expect(deleted).toBeVisible();
    await expect(undo(page)).toBeVisible();

    // Juste avant la fin du délai, compté depuis la suppression d'« ARN », puis juste après.
    await page.clock.runFor(delay / 2 - 500);
    await expect(deleted).toBeVisible();
    await expect(undo(page)).toBeVisible();
    await page.clock.runFor(after - before + 1000);
    await expect(undo(page)).toBeHidden();
    await expect(alert(page)).toContainText("too_many_requests");

    // Le délai a passé pour la page seulement : l'API, elle, accepte encore de remettre la carte.
    await page.clock.resume();
    await retry(page).click();
    await expect(row(page, "ADN")).toBeVisible();
    await expect(row(page, "ARN")).toBeHidden();
    await expect(alert(page)).toHaveCount(0);
    await expect(retry(page)).toBeHidden();
  });
});

test("AC2 — l'API refuse de remettre une carte pendant qu'une autre a son bouton : la raison s'affiche, sans « Réessayer », et le bouton remet l'autre", async ({
  page,
}) => {
  const { fail } = await deleteTwoCards(page, (route) => {
    const { card_ids } = route.request().postDataJSON() as { card_ids: string[] };
    const refused = card_ids.map((id) => ({ id, code: "card_not_found", limit: null }));
    return route.fulfill({ json: { done: [], refused } });
  });

  fail();
  await expect(alert(page)).toContainText("card_not_found");
  await expect(retry(page)).toHaveCount(0);

  await undo(page).click();
  await expect(row(page, "ARN")).toBeVisible();
  await expect(row(page, "ADN")).toBeHidden();
  await expect(alert(page)).toContainText("card_not_found");
});
