import { createCards, expect, expectReadable, signIn, someoneElse, test } from "./app.ts";

test("je supprime mon compte, puis je me reconnecte et j'annule : rien n'est perdu @CA-55", async ({
  page,
  browser,
}) => {
  const email = `${crypto.randomUUID()}@example.com`;
  await signIn(page, { email });
  const name = `Gardé ${crypto.randomUUID().slice(0, 8)}`;
  await createCards(page, name, [["question", "réponse"]]);
  const deck = page.url();
  const sam = await someoneElse(browser);
  await page.getByRole("link", { name: "Partager" }).click();
  await page.getByLabel("Pseudonyme ou e-mail").fill(sam.pseudonym);
  await page.getByRole("button", { name: "Partager" }).click();
  await expect(page.getByText(`@${sam.pseudonym}`).first()).toBeVisible();

  await page.goto("/me/delete");
  await expect(page.getByText(`Deck « ${name} »`)).toBeVisible();
  await expect(page.getByLabel("Proposé d'abord à")).toHaveValue(sam.pseudonym);
  await expectReadable(page);
  await page.getByRole("button", { name: "Supprimer mon compte" }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Supprimer mon compte" }).click();
  await expect(page).toHaveURL(/\/$/);

  await page.goto("/api/auth/start");
  await page.getByLabel("Adresse e-mail").fill(email);
  await page.getByRole("button", { name: "Continuer" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Suppression en cours");
  await expectReadable(page);
  await page.getByRole("button", { name: "Annuler la suppression" }).click();
  await expect(page.getByRole("heading", { level: 1 })).not.toHaveText("Suppression en cours");
  await page.goto(deck);
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(name);
  await sam.leave();
});
