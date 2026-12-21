import { access, createCards, expect, expectReadable, share, signIn, someoneElse, test } from "./app.ts";

test("je confie la gestion : la personne partage sans dépasser son droit @CA-18 @CA-37 @SB-deleguer-sans-depasser-son-droit", async ({
  page,
  browser,
}) => {
  const me = await signIn(page);
  const [friend, other] = [await someoneElse(browser), await someoneElse(browser)];
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  await page.getByRole("link", { name: "Partager" }).click();
  await share(page, friend.pseudonym, "Gestion");
  await expect(access(page, friend.pseudonym)).toContainText("Gestion");

  await friend.page.goto("/decks");
  await friend.page.getByRole("link", { name: "Biologie" }).click();
  await expect(friend.page.getByText("Gérer le deck")).toBeHidden();
  await friend.page.getByRole("link", { name: "Partager" }).click();
  const tooHigh = friend.page.getByRole("option", { name: /Propriété/ });
  await expect(tooHigh).toBeDisabled();
  await expect(tooHigh).toHaveText(/au-dessus de votre droit/);
  await share(friend.page, other.pseudonym);
  await expect(access(friend.page, other.pseudonym)).toContainText("ajouté par vous");
  await expect(access(friend.page, me).getByRole("button")).toHaveCount(0);
  await expectReadable(friend.page);

  await access(friend.page, friend.pseudonym).getByRole("button", { name: "Quitter" }).click();
  await friend.page.getByRole("dialog").getByRole("button", { name: "Quitter" }).click();
  await expect(friend.page.getByText("Aucun deck")).toBeVisible();
  await friend.leave();
  await other.leave();
});

test("je suspends une carte pour tous @CA-07 @CA-06 @SB-suspendre-une-carte-remettre-sa-progression-a-zero", async ({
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
  await page.getByText("Actions").click();
  await page.getByRole("button", { name: "Suspendre pour tous" }).click();
  await expectReadable(page);
  await page.getByRole("dialog").getByRole("button", { name: "Suspendre pour tous" }).click();
  await expect(page.getByText(`Suspendue pour tous par @${me}`)).toBeVisible();

  await friend.page.goto(deck);
  await expect(friend.page.getByText(`Suspendue pour tous par @${me}`)).toBeVisible();
  await friend.page.getByText("Actions").click();
  await expect(friend.page.getByRole("button", { name: "Suspendre", exact: true })).toBeVisible();
  await expect(friend.page.getByRole("button", { name: /pour tous/ })).toHaveCount(0);

  await page.getByText("Actions").click();
  await page.getByRole("button", { name: "Réactiver pour tous" }).click();
  await expect(page.getByText(/Suspendue pour tous/)).toBeHidden();
  await friend.leave();
});
