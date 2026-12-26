import type { Page } from "@playwright/test";
import { createCards, expect, test } from "./app.ts";

const RESTORE = "**/api/selection/restore";

const row = (page: Page, text: string) => page.getByRole("listitem").filter({ hasText: text });
const undo = (page: Page) => page.getByRole("button", { name: "Annuler la suppression" });

/** Un deck de deux cartes, dont « ADN » vient d'être supprimée. L'autre reste : un deck vide n'affiche
 * plus la liste, ni son bouton. Rend le délai d'annulation donné par l'API, en secondes. */
async function deleteCard(page: Page): Promise<number> {
  await createCards(page, "Biologie", [
    ["ADN", "noyau"],
    ["ARN", "messager"],
  ]);
  await page.getByRole("button", { name: "Choisir des cartes" }).click();
  await row(page, "ADN").getByLabel("Choisir cette carte").check();
  await page.getByRole("button", { name: "Supprimer", exact: true }).click();
  const answer = page.waitForResponse("**/api/selection/delete");
  await page.getByRole("dialog").getByRole("button", { name: "Supprimer" }).click();
  const { undo_seconds } = await (await answer).json();
  await expect(page.getByText("1 carte supprimée.")).toBeVisible();
  await expect(row(page, "ADN")).toBeHidden();
  await expect(row(page, "ARN")).toBeVisible();
  return undo_seconds;
}

test.describe("le réseau est coupé", () => {
  test.use({ allowedErrors: /ERR_FAILED/ });

  test("AC1 — l'annulation échoue : l'erreur et le bouton restent après le délai, et un nouvel essai remet la carte", async ({
    page,
  }) => {
    await page.clock.install();
    const undoSeconds = await deleteCard(page);
    expect(undoSeconds).toBeGreaterThan(0);
    const error = page.getByRole("main").getByRole("alert");
    await expect(error).toHaveCount(0);

    await page.route(RESTORE, (route) => route.abort());
    await undo(page).click();
    await expect(error).toContainText("la connexion a échoué");
    await expect(error).toContainText("network");

    // Le délai passe pour la page seulement : l'API, elle, accepte encore l'annulation.
    await page.clock.fastForward((undoSeconds + 1) * 1000);
    await page.clock.runFor(1000); // la page a eu le temps de retirer ce qu'elle retire
    await expect(error).toContainText("network");
    await expect(undo(page)).toBeVisible();
    await expect(row(page, "ADN")).toBeHidden();

    await page.unroute(RESTORE);
    await undo(page).click();
    await expect(page.getByText("1 carte remise.")).toBeVisible();
    await expect(row(page, "ADN")).toBeVisible();
    await expect(error).toHaveCount(0);
  });
});

test("AC2 — un double clic n'envoie qu'une demande, et l'écran annonce la carte remise sans échec", async ({
  page,
}) => {
  await deleteCard(page);
  let sent = 0;
  let release = () => {};
  const released = new Promise<void>((resolve) => (release = resolve));
  // La réponse attend : le second clic arrive pendant l'envoi.
  await page.route(RESTORE, async (route) => {
    sent += 1;
    await released;
    await route.continue();
  });
  await undo(page).dblclick();
  await expect.poll(() => sent).toBeGreaterThan(0);
  release();

  await expect(row(page, "ADN")).toBeVisible();
  expect(sent).toBe(1);
  await expect(page.getByText("1 carte remise.")).toBeVisible();
  await expect(page.getByText("laissée telle quelle")).toHaveCount(0);
  await expect(page.getByRole("main").getByRole("alert")).toHaveCount(0);
});
