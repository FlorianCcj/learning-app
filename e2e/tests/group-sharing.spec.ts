import { createCards, expect, expectReadable, signIn, someoneElse, test } from "./app.ts";

test("je partage un deck avec ma classe : chaque élève qui a accepté le lit, plus après son retrait @CA-17 @CA-30 @CA-59 @SB-preparer-sa-classe", async ({
  page,
  browser,
}) => {
  await signIn(page);
  const lea = await someoneElse(browser);

  await page.goto("/groups/new");
  await page.getByLabel("Nom du groupe").fill("élève-2nde");
  await page.getByLabel("Personnes à inviter").fill(lea.pseudonym);
  await page.getByRole("button", { name: "Créer le groupe" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("élève-2nde");
  const group = page.url();

  await lea.page.goto("/me/groups");
  await lea.page.getByRole("radio", { name: "Non" }).check();
  await lea.page.getByRole("button", { name: "Accepter" }).click();
  await expect(lea.page.getByRole("heading", { level: 1 })).toHaveText("élève-2nde");

  await createCards(page, "Analyse", [["dérivée", "pente"]]);
  await page.getByRole("link", { name: "Partager" }).click();
  await page.getByRole("button", { name: "Partager avec le groupe" }).click();
  await expect(page.getByText("Partagé avec le groupe « élève-2nde ».")).toBeVisible();
  await expect(page.getByText("Groupe élève-2nde")).toBeVisible();
  await expectReadable(page);

  await lea.page.goto("/decks");
  await expect(lea.page.getByRole("link", { name: "Analyse" })).toBeVisible();

  await page.goto(group);
  await page.getByRole("button", { name: "Retirer du groupe" }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Retirer du groupe" }).click();
  await expect(page.getByText("Personne n'a encore accepté.")).toBeVisible();
  await lea.page.reload();
  await expect(lea.page.getByRole("link", { name: "Analyse" })).toHaveCount(0);
  await lea.leave();
});
