import { readFile } from "node:fs/promises";
import { createCards, expect, signIn, someoneElse, test } from "./app.ts";

test("je télécharge mes données : mes decks, mes cartes et ma progression, rien d'un autre @CA-52 @CA-39", async ({
  page,
  browser,
}) => {
  const me = await signIn(page);
  await createCards(page, "Exporté", [["dérivée", "pente"]]);
  const sam = await someoneElse(browser);
  await page.goto("/me");
  const waiting = page.waitForEvent("download");
  await page.getByRole("link", { name: "Télécharger mes données" }).click();
  const download = await waiting;
  expect(download.suggestedFilename()).toMatch(/^learning-app-\d{4}-\d{2}-\d{2}\.json$/);
  const text = await readFile(await download.path(), "utf8");
  const data = JSON.parse(text);
  expect(data.account.pseudonym).toBe(me);
  expect(data.decks.map((deck: { name: string }) => deck.name)).toEqual(["Exporté"]);
  expect(data.decks[0].cards[0].front).toBe("dérivée");
  expect(text).not.toContain(sam.pseudonym);
  await sam.leave();
});

test("j'exporte un deck pour Anki et le réimporte : les cartes y sont @CA-53 @CA-02", async ({
  page,
}) => {
  await signIn(page);
  await createCards(page, "Aller-retour", [
    ["Hund", "chien"],
    ["Katze", "chat"],
  ]);
  const waiting = page.waitForEvent("download");
  await page.getByRole("link", { name: "Exporter pour Anki" }).click();
  const download = await waiting;
  expect(download.suggestedFilename()).toBe("Aller-retour.apkg");
  const buffer = await readFile(await download.path());
  await page.goto("/import");
  await page
    .getByLabel("Fichier")
    .setInputFiles({ name: "retour.apkg", mimeType: "application/octet-stream", buffer });
  await expect(page.getByText("2 cartes créées, dans 1 nouveau deck.")).toBeVisible();
});
