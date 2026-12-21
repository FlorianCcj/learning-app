import { createCards, expect, expectReadable, signIn, someoneElse, test } from "./app.ts";

test("je transmets le rôle de créateur d'un deck : je le garde jusqu'à l'acceptation, puis je reste propriétaire @CA-38", async ({
  page,
  browser,
}) => {
  await signIn(page);
  const name = `Transmis ${crypto.randomUUID().slice(0, 8)}`;
  await createCards(page, name, [["question", "réponse"]]);
  const deck = page.url();
  const sam = await someoneElse(browser);

  await page.getByRole("link", { name: "Partager" }).click();
  await expect(
    page.getByRole("heading", { name: "Transmettre le rôle de créateur" }),
  ).toBeVisible();
  await page.getByLabel("Pseudonyme de la personne").fill(sam.pseudonym);
  await page.getByRole("button", { name: "Proposer le rôle" }).click();
  await expect(page.getByText(`Proposé à @${sam.pseudonym}`)).toBeVisible();
  await expectReadable(page);

  await sam.page.goto("/notifications");
  await sam.page.getByRole("link", { name: "Ouvrir" }).first().click();
  await expect(sam.page.getByRole("heading", { level: 1 })).toHaveText(
    "Rôles de créateur proposés",
  );
  await expect(sam.page.getByText(`Deck « ${name} »`)).toBeVisible();
  await expectReadable(sam.page);
  await sam.page.getByRole("button", { name: "Accepter le rôle" }).click();
  await sam.page.getByRole("dialog").getByRole("button", { name: "Accepter le rôle" }).click();
  await expect(sam.page.getByText("Aucun rôle ne vous est proposé.")).toBeVisible();

  await page.goto(deck);
  await expect(page.getByText("Propriété", { exact: true })).toBeVisible();
  await expect(page.getByText(`de @${sam.pseudonym}`)).toBeVisible();
  await sam.leave();
});
