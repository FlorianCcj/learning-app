import { createCards, expect, expectReadable, grade, showAnswer, startLearning, test } from "./app.ts";

const CARDS: [string, string][] = [
  ["Où se trouve l'ADN ?", "Dans le noyau"],
  ["Quel organite produit l'énergie ?", "La mitochondrie"],
];

test(
  "je vois le recto, puis le verso et les quatre notes",
  { tag: ["@CA-04", "@SB-faire-sa-revision-du-jour"] },
  async ({ page }) => {
    await createCards(page, "Biologie", CARDS);
    await startLearning(page);

    await expect(page.getByText(CARDS[0][0])).toBeVisible();
    await expect(page.getByText(CARDS[0][1])).toHaveCount(0);
    for (const name of ["À revoir", "Difficile", "Bien", "Facile"])
      await expect(grade(page, name)).toHaveCount(0);
    await expectReadable(page);

    await showAnswer(page).click();
    await expect(page.getByText(CARDS[0][1])).toBeVisible();
    await expect(grade(page, "À revoir")).toContainText("10 minutes");
    for (const name of ["Difficile", "Bien", "Facile"])
      await expect(grade(page, name)).toContainText(/\d+ jours?/);
    for (const button of await page.getByRole("main").getByRole("button").all())
      expect((await button.boundingBox())?.height).toBeGreaterThanOrEqual(44);
    await expectReadable(page);

    await grade(page, "Bien").click();
    await expect(page.getByText(CARDS[1][0])).toBeVisible();
    await expect(page.getByText(CARDS[0][0])).toHaveCount(0);
    await showAnswer(page).click();
    await grade(page, "Facile").click();

    await expect(page.getByRole("heading", { name: "Session terminée" })).toBeVisible();
    await expect(page.getByText("2 cartes révisées")).toBeVisible();
    await expect(page.getByText(/1 carte dans 2 jours/)).toBeVisible();
    await expectReadable(page);
  },
);

test(
  "les notes annoncent des retours de plus en plus lointains, et « à revoir » revient dans la session",
  { tag: "@CA-05" },
  async ({ page }) => {
    await createCards(page, "Biologie", CARDS);
    await startLearning(page);
    await showAnswer(page).click();
    const days = [];
    for (const name of ["Difficile", "Bien", "Facile"])
      days.push(Number((await grade(page, name).textContent())?.match(/(\d+) jour/)?.[1]));
    expect(days).toEqual([...new Set(days)].sort((a, b) => a - b));

    await grade(page, "À revoir").click();
    await expect(page.getByText(CARDS[1][0])).toBeVisible();
    await showAnswer(page).click();
    await grade(page, "Bien").click();
    await expect(page.getByText(CARDS[0][0])).toBeVisible();
    await showAnswer(page).click();
    await grade(page, "Bien").click();
    await expect(page.getByText("2 cartes révisées")).toBeVisible();

    await page.getByRole("link", { name: "Revenir au deck" }).click();
    await page.getByRole("link", { name: "Réviser" }).click();
    await expect(page.getByText("Rien à réviser pour l'instant")).toBeVisible();
  },
);

test("j'annule ma dernière note", { tag: "@CA-08" }, async ({ page }) => {
  await createCards(page, "Biologie", CARDS.slice(0, 1));
  await startLearning(page);
  const undo = page.getByRole("button", { name: "Annuler la dernière note" });
  await expect(undo).toBeDisabled();
  await showAnswer(page).click();
  const before = await page.getByRole("group", { name: "Votre note" }).innerText();
  await grade(page, "Facile").click();
  await expect(page.getByRole("heading", { name: "Session terminée" })).toBeVisible();

  await undo.click();
  await expect(page.getByText(CARDS[0][0])).toBeVisible();
  await expect(page.getByText(CARDS[0][1])).toHaveCount(0);
  await expect(undo).toBeDisabled();
  await showAnswer(page).click();
  expect(await page.getByRole("group", { name: "Votre note" }).innerText()).toBe(before);

  // Plus aucune note : la carte est nouvelle, et l'app explique de nouveau les notes.
  await page.reload();
  await page.getByRole("button", { name: "Apprendre" }).click();
  await page.getByRole("button", { name: "Compris" }).click();
  await expect(page.getByText(CARDS[0][0])).toBeVisible();
});

test(
  "je révise une session entière au clavier",
  { tag: ["@CA-58", "@SB-reviser-et-saisir-sur-ordinateur"] },
  async ({ page }) => {
    await createCards(page, "Biologie", CARDS);
    await page.getByRole("link", { name: "Réviser" }).focus();
    await page.keyboard.press("Enter");
    await expect(page.getByRole("heading", { name: "Rien à réviser" })).toBeFocused();
    await page.keyboard.press("Tab");
    await expect(page.getByLabel("Nombre de cartes")).toBeFocused();
    await page.keyboard.press("Enter");
    await expect(page.getByRole("button", { name: "Compris" })).toBeFocused();
    await page.keyboard.press("Enter");

    await expect(showAnswer(page)).toBeFocused();
    await expect(showAnswer(page)).toHaveAccessibleDescription(CARDS[0][0]);
    const announced = page.getByRole("main").locator("[aria-live=polite]");
    await expect(announced).toHaveText("");
    await page.keyboard.press("Space");
    await expect(announced).toContainText(CARDS[0][1]);
    await page.keyboard.press("1");

    // Deuxième carte : Espace marche où que soit le focus, et on peut aussi passer par Tab.
    await expect(page.getByText(CARDS[1][0])).toBeVisible();
    await expect(showAnswer(page)).toBeFocused();
    await page.evaluate(() => (document.activeElement as HTMLElement).blur());
    await page.keyboard.press("Space");
    await expect(page.getByRole("group", { name: "Votre note" })).toBeFocused();
    for (let i = 0; i < 3; i++) await page.keyboard.press("Tab");
    await expect(grade(page, "Bien")).toBeFocused();
    await page.keyboard.press("Enter");

    await expect(page.getByText(CARDS[0][0])).toBeVisible();
    await page.keyboard.press("3"); // sans la réponse affichée, une note ne compte pas
    await page.keyboard.press("Space");
    await expect(announced).toContainText(CARDS[0][1]);
    await page.keyboard.press("3");
    await expect(page.getByText("2 cartes révisées")).toBeVisible();
    await expect(page.getByRole("heading", { name: "Session terminée" })).toBeFocused();
  },
);

test.describe("sans réseau", () => {
  test.use({ allowedErrors: /ERR_FAILED/ });

  test("la carte reste là et la note peut être redonnée", async ({ page }) => {
    await createCards(page, "Biologie", CARDS.slice(0, 1));
    await startLearning(page);
    await showAnswer(page).click();
    await page.route("**/api/ratings", (route) => route.abort());
    await grade(page, "Bien").click();
    await expect(page.getByRole("main").getByRole("alert")).toContainText("connexion");
    await expect(page.getByText(CARDS[0][1])).toBeVisible();

    await page.unroute("**/api/ratings");
    await grade(page, "Bien").click();
    await expect(page.getByText("1 carte révisée", { exact: true })).toBeVisible();
  });
});
