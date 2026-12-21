import { randomUUID } from "node:crypto";
import type { Page } from "@playwright/test";
import {
  createCards,
  createDeck,
  daysPass,
  deckIdOf,
  expect,
  expectReadable,
  grade,
  showAnswer,
  startLearning,
  test,
} from "./app.ts";

const numbered = (count: number) =>
  Array.from({ length: count }, (_, i): [string, string] => [`Question ${i + 1}`, `Réponse ${i + 1}`]);

async function answer(page: Page, name: string) {
  await showAnswer(page).click();
  await grade(page, name).click();
}

test(
  "avec beaucoup de cartes à échéance, je choisis la taille de ma session",
  { tag: ["@CA-64", "@SB-reprendre-apres-une-absence-continuer-sans-reseau"] },
  async ({ page }) => {
    test.setTimeout(90_000);
    await createDeck(page, "Vocabulaire");
    const deck = deckIdOf(page);
    const headers = { origin: new URL(page.url()).origin };
    for (let i = 0; i < 300; i += 20) {
      await Promise.all(
        numbered(20).map(async ([front, back]) => {
          const card = await page.request.post(`/api/decks/${deck}/cards`, { headers, data: { front, back } });
          const data = { id: randomUUID(), card_id: (await card.json()).id, grade: "hard" };
          expect((await page.request.post("/api/ratings", { headers, data })).status()).toBe(200);
        }),
      );
    }
    daysPass(deck, 1);

    await page.goto("/review");
    await expect(page.getByText("300 cartes à réviser").first()).toBeVisible();
    await expectReadable(page);
    await page.getByRole("link", { name: "Réviser", exact: true }).last().click();
    await page.waitForURL("**/review/session");
    await expect(page.getByText("300 cartes à réviser")).toBeVisible();
    await expectReadable(page);
    await page.getByRole("button", { name: "20 cartes" }).click();
    await expect(page.getByText("1 sur 20")).toBeVisible();
    for (let i = 1; i <= 20; i++) {
      await expect(page.getByText(`${i} sur 20`)).toBeVisible();
      await answer(page, "Bien");
    }
    await expect(page.getByText("20 cartes révisées")).toBeVisible();
    await expect(page.getByText("Encore 280 cartes à réviser")).toBeVisible();
    await page.getByRole("button", { name: "Continuer" }).click();
    await expect(page.getByText("1 sur 20")).toBeVisible();
  },
);

test("l'app propose d'apprendre des cartes nouvelles, et retient leur nombre", { tag: "@CA-63" }, async ({ page }) => {
  await createCards(page, "Biologie", numbered(5));
  const address = page.url();
  await page.getByRole("link", { name: "Réviser" }).click();
  await expect(page.getByText("5 nouvelles, 0 fragile")).toBeVisible();
  const number = page.getByLabel("Nombre de cartes");
  await expect(number).toHaveValue("20");
  await expectReadable(page);
  await number.fill("2");
  await page.getByRole("button", { name: "Apprendre" }).click();
  await page.getByRole("button", { name: "Compris" }).click();
  await expect(page.getByText("1 sur 2")).toBeVisible();
  await answer(page, "Bien");
  await answer(page, "Bien");

  // Fin de session : le même nombre est proposé de nouveau, ici et à la prochaine visite.
  await expect(page.getByText("2 cartes révisées")).toBeVisible();
  await expect(page.getByText("3 nouvelles, 0 fragile")).toBeVisible();
  await expect(number).toHaveValue("2");
  await page.goto(address);
  await page.getByRole("link", { name: "Réviser" }).click();
  await expect(number).toHaveValue("2");
  await page.getByRole("button", { name: "Apprendre" }).click();
  await expect(page.getByText("Question 3")).toBeVisible();
});

test("apprendre montre les nouvelles, puis les fragiles", { tag: ["@CA-10", "@SB-choisir-comment-je-revise"] }, async ({ page }) => {
  await createCards(page, "Biologie", numbered(3));
  await startLearning(page);
  await answer(page, "À revoir");
  await expect(page.getByText("Question 2")).toBeVisible();

  await page.goto("/review");
  await expect(page.getByText("2 nouvelles, 1 fragile")).toBeVisible();
  await page.getByRole("link", { name: "Apprendre" }).click();
  await page.getByRole("button", { name: "Apprendre" }).click();
  for (const question of ["Question 2", "Question 3", "Question 1"]) {
    await expect(page.getByText(question)).toBeVisible();
    await expect(page.getByText("Biologie")).toBeVisible();
    await answer(page, "Bien");
  }
  await expect(page.getByText("3 cartes révisées")).toBeVisible();
});

test(
  "bachoter présente tout, en boucle, sans changer le rythme",
  { tag: ["@CA-09", "@CA-11", "@SB-choisir-ce-que-je-revise"] },
  async ({ page }) => {
    await createCards(page, "Biologie", numbered(2));
    const address = page.url();
    await startLearning(page);
    await answer(page, "Bien");
    await answer(page, "Bien");
    await expect(page.getByText("2 cartes dans 2 jours")).toBeVisible();

    await page.goto(address);
    await page.getByRole("link", { name: "Réviser" }).click();
    await expect(page.getByText("2 cartes dans 2 jours")).toBeVisible();
    await page.getByRole("button", { name: "Réviser quand même" }).click();
    await expect(page.getByText("ne change pas")).toBeVisible();
    await expectReadable(page);
    await answer(page, "À revoir");
    await expect(page.getByText("Question 2")).toBeVisible();
    await answer(page, "Difficile");
    for (const question of ["Question 2", "Question 1"]) {
      await expect(page.getByText(question)).toBeVisible();
      await answer(page, "Bien");
    }
    await expect(page.getByText("2 cartes révisées")).toBeVisible();
    await expect(page.getByText("2 cartes dans 2 jours")).toBeVisible();
  },
);

test(
  "je mets une carte de côté, je la reprends, je la remets à zéro",
  { tag: ["@CA-72", "@SB-retrouver-et-reactiver-une-carte-suspendue"] },
  async ({ page }) => {
    await createCards(page, "Biologie", numbered(2));
    const address = page.url();
    await startLearning(page);
    await answer(page, "Bien");
    await answer(page, "À revoir");
    await expect(showAnswer(page)).toBeVisible(); // seule carte restante : elle revient aussitôt
    await page.goto(address);
    await expect(page.getByText("0 nouvelle, 1 fragile, 1 acquise")).toBeVisible();

    const card = page.getByRole("main").getByRole("listitem").first();
    const choose = async (name: string) => {
      await card.getByText("Actions").click();
      await card.getByRole("button", { name }).click();
    };
    await choose("Suspendre");
    await expect(card.getByText("Suspendue")).toBeVisible();
    await expect(page.getByText("0 nouvelle, 1 fragile, 0 acquise, 1 suspendue")).toBeVisible();
    await expectReadable(page);
    await page.getByRole("link", { name: "Bachoter" }).click();
    await expect(page.getByText("1 sur 1")).toBeVisible();
    await expect(page.getByText("Question 2")).toBeVisible();

    await page.goto(address);
    await choose("Réactiver");
    await expect(page.getByText("0 nouvelle, 1 fragile, 1 acquise")).toBeVisible();

    await choose("Remettre à zéro");
    await expect(card.getByText("pour vous seulement")).toBeVisible();
    await expectReadable(page);
    await card.getByRole("dialog").getByRole("button", { name: "Remettre à zéro" }).click();
    await expect(page.getByText("1 nouvelle, 1 fragile, 0 acquise")).toBeVisible();

    await page.goto("/decks");
    await expect(page.getByRole("main").getByRole("listitem")).toContainText("2 cartes");
  },
);

test("la navigation mène à Réviser et à Decks", async ({ page }) => {
  await page.goto("/decks");
  const navigation = page.getByRole("navigation");
  await expect(navigation.getByRole("link", { name: "Decks" })).toHaveAttribute("aria-current", "page");
  await navigation.getByRole("link", { name: "Réviser" }).click();
  await expect(page.getByRole("heading", { name: "Réviser" })).toBeVisible();
  await expect(page.getByText("Aucun deck pour l'instant")).toBeVisible();
  await expectReadable(page);
});
