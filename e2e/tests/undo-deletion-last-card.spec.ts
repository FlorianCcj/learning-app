import type { Page } from "@playwright/test";
import { createCards, expect, test } from "./app.ts";

const row = (page: Page, text: string) => page.getByRole("listitem").filter({ hasText: text });
const undo = (page: Page) => page.getByRole("button", { name: "Annuler la suppression" });
const deleted = (page: Page) => page.getByText("1 carte supprimée.");
const now = (page: Page) => page.evaluate(() => Date.now());

/** Supprime la seule carte du deck, par son menu. Rend le délai donné par l'API et, à l'heure de la
 * page, deux instants entre lesquels ce délai commence. En millisecondes. */
async function deleteOnlyCard(page: Page, text: string) {
  await row(page, text).getByText("Actions").click();
  await row(page, text).getByRole("button", { name: "Supprimer", exact: true }).click();
  const answer = page.waitForResponse("**/api/selection/delete");
  const before = await now(page);
  await page.getByRole("dialog").getByRole("button", { name: "Supprimer" }).click();
  const { undo_seconds } = await (await answer).json();
  // La page est recalculée sans carte : avant cela, le bouton est là même avec le défaut.
  await expect(page.getByText("Aucune carte", { exact: true })).toBeVisible();
  await expect(row(page, text)).toBeHidden();
  await expect(deleted(page)).toBeVisible();
  await expect(undo(page)).toBeVisible();
  return { delay: undo_seconds * 1000, before, after: await now(page) };
}

test("AC1 — la seule carte d'un deck est supprimée : le message et le bouton restent pendant le délai, le bouton remet la carte, puis ils disparaissent", async ({
  page,
}) => {
  await page.clock.install();
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  await deleteOnlyCard(page, "ADN");

  await undo(page).click();
  await expect(page.getByText("1 carte remise.")).toBeVisible();
  await expect(row(page, "ADN")).toBeVisible();
  await expect(undo(page)).toBeHidden();

  // Sans clic. L'horloge de la page s'arrête une seconde avant la fin du délai, puis la dépasse.
  const { delay, before, after } = await deleteOnlyCard(page, "ADN");
  expect(delay).toBeGreaterThan(1000);
  await page.clock.pauseAt(before + delay - 1000);
  await page.clock.runFor(500); // la page a eu le temps de retirer ce qu'elle retire
  await expect(deleted(page)).toBeVisible();
  await expect(undo(page)).toBeVisible();

  await page.clock.runFor(after - before + 1000);
  await expect(undo(page)).toBeHidden();
  await expect(deleted(page)).toBeHidden();
  await expect(row(page, "ADN")).toBeHidden();
});
