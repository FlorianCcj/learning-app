import { createCards, expect, expectReadable, share, signIn, someoneElse, test } from "./app.ts";

// Une page refusée exprès : le navigateur l'écrit dans la console.
test.use({ allowedErrors: /status of 4(04|22)/ });

test("je partage une seule carte, sans montrer son deck @CA-19 @SB-partager-une-seule-carte", async ({
  page,
  browser,
}) => {
  const me = await signIn(page);
  const friend = await someoneElse(browser);
  await createCards(page, "Biologie", [
    ["ADN", "noyau"],
    ["Secret", "réponse"],
  ]);
  const deck = page.url();
  await page.getByRole("listitem").filter({ hasText: "ADN" }).getByText("Actions").click();
  await page.getByRole("listitem").filter({ hasText: "ADN" }).getByRole("link", { name: "Partager" }).click();
  await expect(page.getByRole("main")).toContainText("ADN");
  await share(page, friend.pseudonym);
  await expectReadable(page);

  await friend.page.goto("/decks");
  await friend.page.getByRole("link", { name: "Cartes partagées avec moi" }).click();
  await expect(friend.page.getByText("ADN")).toBeVisible();
  await expect(friend.page.getByText(`de @${me}`)).toBeVisible();
  await expect(friend.page.getByText("Secret")).toBeHidden();
  await expect(friend.page.getByText("Biologie")).toBeHidden();
  await expectReadable(friend.page);
  await friend.page.getByRole("button", { name: "Ajouter à mes révisions" }).click();
  await expect(friend.page.getByRole("button", { name: "Retirer de mes révisions" })).toBeVisible();
  await friend.page.goto("/review/session?mode=learn");
  await friend.page.getByRole("button", { name: "Apprendre" }).click();
  await friend.page.getByRole("button", { name: "Compris" }).click();
  await expect(friend.page.getByText("ADN")).toBeVisible();
  expect((await friend.page.goto(deck))!.status()).toBe(404);
  await friend.leave();
});

test("je copie un deck partagé : il est à moi et ne suit plus l'original @CA-94", async ({
  page,
  browser,
}) => {
  await signIn(page);
  const friend = await someoneElse(browser);
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  const deck = page.url();
  await page.getByRole("link", { name: "Partager" }).click();
  await share(page, friend.pseudonym);
  await friend.page.goto(deck);
  await friend.page.getByRole("button", { name: "Copier ce deck" }).click();
  await expectReadable(friend.page);
  await friend.page.getByRole("dialog").getByRole("button", { name: "Copier ce deck" }).click();
  await expect(friend.page.getByText("Copié de « Biologie »")).toBeVisible();
  await expect(friend.page.getByText("Privé")).toBeVisible();
  const copy = friend.page.url();
  expect(copy).not.toBe(deck);

  await page.goto(deck);
  await page.getByText("Actions").click();
  await page.getByRole("button", { name: "Modifier" }).click();
  await page.getByRole("dialog").getByRole("textbox", { name: "Recto" }).fill("ARN");
  await page.getByRole("dialog").getByRole("button", { name: "Enregistrer" }).click();
  await expect(page.getByRole("dialog")).toBeHidden();
  await friend.page.goto(copy);
  await expect(friend.page.getByText("ADN")).toBeVisible();

  await friend.page.goto("/decks?show=shared");
  await expect(friend.page.getByRole("listitem").filter({ hasText: "Biologie" })).toHaveCount(1);
  await expectReadable(friend.page);
  await friend.leave();
});

test("je copie une carte dans un nouveau deck @SB-copier-une-carte-dans-un-de-mes-decks", async ({
  page,
}) => {
  await signIn(page);
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  await page.getByText("Actions").click();
  await page.getByRole("button", { name: "Copier dans un de mes decks" }).click();
  const dialog = page.getByRole("dialog");
  await dialog.getByLabel("Deck").selectOption("Nouveau deck");
  await expectReadable(page);
  await dialog.getByRole("button", { name: "Copier" }).click();
  await expect(dialog.getByLabel("Nom du nouveau deck")).toBeFocused();
  await dialog.getByLabel("Nom du nouveau deck").fill("Génétique");
  await dialog.getByRole("button", { name: "Copier" }).click();
  await expect(page.getByRole("heading", { name: "Génétique" })).toBeVisible();
  await expect(page.getByText("Copié de « Biologie »")).toBeVisible();
});
