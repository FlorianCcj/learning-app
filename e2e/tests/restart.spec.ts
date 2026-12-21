import { execFileSync } from "node:child_process";
import { createDeck, expect, fillCard, test } from "./app.ts";

// Le projet, les ports et les réglages de la stack viennent de `make test-e2e`.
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
