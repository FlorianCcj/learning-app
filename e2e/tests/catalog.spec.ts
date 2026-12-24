import { createCards, expect, expectReadable, signIn, someoneElse, test } from "./app.ts";

test("je publie un deck avec des étiquettes publiques ; on le trouve, l'ajoute et le copie ; je le repasse en privé @CA-13 @CA-25 @CA-73 @CA-80 @SB-publier-trouver-copier", async ({
  page,
  browser,
}) => {
  await signIn(page);
  const sam = await someoneElse(browser);
  // Le catalogue est commun aux tests qui tournent en même temps : des noms à ce test.
  const name = `Fonctions ${crypto.randomUUID().slice(0, 8)}`;
  const level = `2nde-${crypto.randomUUID().slice(0, 6)}`;
  await createCards(page, name, [["dérivée", "pente"]]);
  await page.getByRole("link", { name: "Publier" }).click();
  await expect(
    page.getByText("le pseudonyme de sa création est visible de tous"),
  ).toBeVisible();
  await page.getByLabel("Étiquettes publiques").fill(`Maths, ${level}`);
  await page.getByLabel("Langue du deck").selectOption("fr");
  await expectReadable(page);
  await page.getByRole("button", { name: "Publier" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(name);
  await expect(page.getByText("Public", { exact: true })).toBeVisible();
  const deck = page.url();

  await sam.page.goto("/decks");
  await sam.page.getByRole("link", { name: "Catalogue" }).first().click();
  await expect(sam.page.getByRole("heading", { level: 1 })).toHaveText("Catalogue");
  await sam.page.getByLabel("Étiquettes publiques").fill(`maths, ${level.toUpperCase()}`);
  await sam.page.getByRole("button", { name: "Chercher" }).click();
  await expect(sam.page.getByText("1 deck trouvé")).toBeVisible();
  await expectReadable(sam.page);
  await sam.page.getByLabel("Étiquettes publiques").fill("");
  await sam.page.getByLabel("Nom du deck").fill(name.toLowerCase());
  await sam.page.getByRole("button", { name: "Chercher" }).click();
  await sam.page.getByRole("link", { name }).click();
  await expect(sam.page.getByText("Ce deck n'est pas dans vos révisions.")).toBeVisible();
  await sam.page.getByRole("button", { name: "Ajouter à mes révisions" }).click();
  await expect(
    sam.page.getByRole("button", { name: "Retirer de mes révisions" }),
  ).toBeVisible();
  await sam.page.goto("/decks");
  await expect(sam.page.getByRole("link", { name })).toBeVisible();

  await page.goto(deck);
  await page.getByRole("link", { name: "Publication" }).click();
  await page.getByRole("button", { name: "Tout de suite" }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Tout de suite" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(name);
  await expect(page.getByText("Public", { exact: true })).toHaveCount(0);
  await sam.page.goto(`/catalog?text=${encodeURIComponent(name)}`);
  await expect(sam.page.getByText("Aucun deck trouvé")).toBeVisible();
  await sam.leave();
});

test("sans compte, pas de catalogue @CA-54", async ({ page }) => {
  await page.goto("/catalog");
  await expect(page.getByText("Le catalogue demande un compte.")).toBeVisible();
  await expectReadable(page);
});
