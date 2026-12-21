import { execFileSync } from "node:child_process";
import { createCards, createDeck, expect, fillCard, grade, showAnswer, startLearning, test } from "./app.ts";

// Le projet, les ports et les réglages de la stack viennent de `make test-e2e`.
// Ces tests arrêtent la stack : jamais deux à la fois.
test.describe.configure({ mode: "default" });

const compose = (...args: string[]) =>
  execFileSync("docker", ["compose", ...args], { cwd: "..", stdio: "pipe" });

test(
  "mes decks et mes cartes sont là après un redémarrage",
  { tag: "@CA-29" },
  async ({ page }) => {
    test.setTimeout(120_000);
    await createDeck(page, "Biologie");
    await fillCard(page, "Où se trouve l'ADN ?", "Dans le noyau");
    await page.getByRole("button", { name: "Ajouter", exact: true }).click();
    await expect(page.getByText("Dans le noyau")).toBeVisible();

    compose("down"); // sans --volumes : les données restent, les conteneurs disparaissent
    compose("up", "--wait");

    await page.goto("/decks");
    await page.getByRole("link", { name: /Biologie/ }).click();
    await expect(page.getByText("Où se trouve l'ADN ?")).toBeVisible();
    await expect(page.getByText("Dans le noyau")).toBeVisible();
  },
);

test("ma progression est intacte après un redémarrage", { tag: "@CA-29" }, async ({ page }) => {
  test.setTimeout(120_000);
  await createCards(page, "Biologie", [
    ["Déjà notée", "Réponse"],
    ["Pas encore notée", "Réponse"],
  ]);
  await startLearning(page);
  await showAnswer(page).click();
  await grade(page, "Bien").click();
  await expect(page.getByText("Pas encore notée")).toBeVisible();

  compose("down");
  compose("up", "--wait");

  await page.goto("/review");
  await expect(page.getByText("1 nouvelle, 0 fragile")).toBeVisible();
  await page.getByRole("link", { name: "Apprendre" }).click();
  await page.getByRole("button", { name: "Apprendre" }).click();
  await expect(page.getByText("Pas encore notée")).toBeVisible();
  await expect(page.getByText("1 sur 1")).toBeVisible();
});
