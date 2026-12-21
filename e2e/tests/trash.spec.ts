import { createCards, expect, expectReadable, share, signIn, someoneElse, test } from "./app.ts";

test.use({ allowedErrors: /status of 404/ });

test("je supprime un deck en différé, on le copie, je change d'avis @CA-21 @CA-60 @SB-supprimer-un-deck", async ({
  page,
  browser,
}) => {
  const me = await signIn(page);
  const friend = await someoneElse(browser);
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  const deck = page.url();
  await page.getByRole("link", { name: "Partager" }).click();
  await share(page, friend.pseudonym, "Édition");

  await page.goto(deck);
  await page.getByText("Gérer le deck").click();
  await page.getByRole("button", { name: "Supprimer le deck" }).click();
  const dialog = page.getByRole("dialog");
  await expect(dialog).toContainText("1 autre personne y a accès");
  await expect(dialog.getByRole("radio", { name: "Dans 30 jours" })).toBeChecked();
  await expectReadable(page);
  await dialog.getByRole("button", { name: "Supprimer le deck" }).click();
  await page.waitForURL("**/decks");
  await expect(page.getByRole("main")).toContainText("Supprimé");

  await friend.page.goto("/notifications");
  await expect(friend.page.getByText(`@${me} a supprimé le deck « Biologie »`)).toBeVisible();
  await friend.page.getByRole("listitem").filter({ hasText: "a supprimé" }).getByRole("link").click();
  await expect(friend.page.getByText(`Supprimé par @${me}. Effacé dans 30 jours.`)).toBeVisible();
  await expect(friend.page.getByRole("link", { name: "Réviser" })).toBeVisible();
  await expect(friend.page.getByRole("link", { name: "Ajouter des cartes" })).toBeHidden();
  await expectReadable(friend.page);
  await friend.page.getByRole("button", { name: "Copier ce deck" }).click();
  await friend.page.getByRole("dialog").getByRole("button", { name: "Copier ce deck" }).click();
  await expect(friend.page.getByText("Copié de « Biologie »")).toBeVisible();

  await page.getByRole("link", { name: "Corbeille" }).click();
  await expectReadable(page);
  await page.getByRole("button", { name: "Annuler la suppression" }).click();
  await expect(page.getByText("La corbeille est vide.")).toBeVisible();
  await friend.page.goto(deck);
  await expect(friend.page.getByRole("link", { name: "Ajouter des cartes" })).toBeVisible();
  await friend.leave();
});

test("je supprime tout de suite : chacun retrouve ses cartes @CA-22", async ({ page, browser }) => {
  await signIn(page);
  const friend = await someoneElse(browser);
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  const deck = page.url();
  await page.getByRole("link", { name: "Partager" }).click();
  await share(page, friend.pseudonym, "Édition");
  await friend.page.goto(deck);
  const origin = new URL(page.url()).origin;
  const added = await friend.page.request.post(`/api${new URL(deck).pathname}/cards`, {
    headers: { origin },
    data: { front: "ARN", back: "ribosome" },
  });
  expect(added.status()).toBe(201);

  await page.goto(deck);
  await page.getByText("Gérer le deck").click();
  await page.getByRole("button", { name: "Supprimer le deck" }).click();
  const dialog = page.getByRole("dialog");
  await expect(dialog).toContainText(`dont 1 de @${friend.pseudonym}`);
  await dialog.getByRole("radio", { name: "Tout de suite" }).check();
  await dialog.getByRole("button", { name: "Supprimer le deck" }).click();
  await page.waitForURL("**/decks");

  expect((await friend.page.goto(deck))!.status()).toBe(404);
  await friend.page.goto("/decks/trash");
  await expectReadable(friend.page);
  await friend.page.getByRole("link", { name: "Biologie · vos cartes" }).click();
  await expect(friend.page.getByText("ARN", { exact: true })).toBeVisible();
  await expect(friend.page.getByText("ADN", { exact: true })).toHaveCount(0);
  await expectReadable(friend.page);
  await friend.page.getByRole("button", { name: "Copier ce deck" }).click();
  await friend.page.getByRole("dialog").getByRole("button", { name: "Copier ce deck" }).click();
  await expect(friend.page.getByText("Copié de « Biologie »")).toBeVisible();
  await friend.leave();
});
