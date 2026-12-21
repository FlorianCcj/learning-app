import { AxeBuilder } from "@axe-core/playwright";
import { expect, test as base, type Page } from "@playwright/test";

/** Un test échoue si la page écrit une erreur dans la console, sauf celles qu'il annonce. */
export const test = base.extend<{ allowedErrors: RegExp | null; noConsoleError: void }>({
  allowedErrors: [null, { option: true }],
  noConsoleError: [
    async ({ page, allowedErrors }, use) => {
      const errors: string[] = [];
      page.on("pageerror", (error) => errors.push(String(error)));
      page.on("console", (message) => {
        if (message.type() === "error") errors.push(message.text());
      });
      await use();
      expect(errors.filter((error) => !allowedErrors?.test(error))).toEqual([]);
    },
    { auto: true },
  ],
});

export { expect };

/** Crée un deck depuis l'accueil et s'arrête sur sa première carte, où l'app conduit (D-49). */
export async function createDeck(page: Page, name: string) {
  await page.goto("/");
  await page.getByRole("link", { name: "Créer un deck" }).click();
  await page.getByLabel("Nom").fill(name);
  await page.getByRole("button", { name: "Créer" }).click();
  await expect(page.getByLabel("Recto")).toBeFocused();
}

export async function fillCard(page: Page, front: string, back: string) {
  await page.getByLabel("Recto").fill(front);
  await page.getByLabel("Verso").fill(back);
}

/** Écran lisible par tous : sans défaut connu d'accessibilité ni défilement horizontal. */
export async function expectReadable(page: Page) {
  const { violations } = await new AxeBuilder({ page }).analyze();
  expect(violations.map(({ id, nodes }) => [id, nodes.map((node) => node.html)])).toEqual([]);
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow).toBe(0);
}

/** Crée un deck et ses cartes, « recto → verso », puis s'arrête sur la page du deck. */
export async function createCards(page: Page, name: string, cards: [string, string][]) {
  await createDeck(page, name);
  for (const [index, [front, back]] of cards.entries()) {
    await fillCard(page, front, back);
    const last = index === cards.length - 1;
    await page.getByRole("button", { name: last ? "Ajouter" : "Ajouter et continuer", exact: true }).click();
    if (!last) await expect(page.getByLabel("Recto")).toHaveValue("");
  }
  await expect(page.getByRole("heading", { name })).toBeVisible();
}
