import { execFileSync } from "node:child_process";
import { AxeBuilder } from "@axe-core/playwright";
import { expect, test as base, type Browser, type Page } from "@playwright/test";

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
  await expect(page.getByRole("textbox", { name: "Recto" })).toBeFocused();
}

export async function fillCard(page: Page, front: string, back: string) {
  await page.getByRole("textbox", { name: "Recto" }).fill(front);
  await page.getByRole("textbox", { name: "Verso" }).fill(back);
}

/** Écran lisible par tous : sans défaut connu d'accessibilité ni défilement horizontal. */
export async function expectReadable(page: Page) {
  // Le titre est remis un instant après une mise à jour de la page.
  await expect(page).toHaveTitle(/./);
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
    await page
      .getByRole("button", { name: last ? "Ajouter" : "Ajouter et continuer", exact: true })
      .click();
    if (!last) await expect(page.getByRole("textbox", { name: "Recto" })).toHaveValue("");
  }
  await expect(page.getByRole("heading", { name })).toBeVisible();
}

export const showAnswer = (page: Page) => page.getByRole("button", { name: "Voir la réponse" });
export const grade = (page: Page, name: string) =>
  page.getByRole("button", { name: new RegExp(`^${name}`) });

/** Depuis la page d'un deck dont toutes les cartes sont nouvelles : l'app propose de les
 * apprendre (D-93), puis explique les notes, la première fois (D-105). */
export async function startLearning(page: Page) {
  await page.getByRole("link", { name: "Réviser" }).click();
  await expect(page.getByText("Rien à réviser pour l'instant")).toBeVisible();
  await page.getByRole("button", { name: "Apprendre" }).click();
  await expect(page.getByText("je ne savais pas")).toBeVisible();
  await page.getByRole("button", { name: "Compris" }).click();
  await expect(showAnswer(page)).toBeVisible();
}

const SHIFT = `
import os, sqlite3, sys
base = sqlite3.connect(os.environ["DATABASE_URL"].removeprefix("sqlite:///"), timeout=20)
deck, days = sys.argv[1], "-" + sys.argv[2] + " days"
base.execute("""UPDATE progress SET due_on = date(due_on, ?), reviewed_on = date(reviewed_on, ?),
  again_at = strftime('%Y-%m-%d %H:%M:%f', again_at, ?)
  WHERE card_id IN (SELECT id FROM cards WHERE deck_id = ?)""", (days, days, days, deck))
base.commit()
`;

/** Des jours passent pour ce deck : ses dates reculent dans la base, l'app ne change pas. */
export function daysPass(deckId: string, days: number) {
  execFileSync(
    "docker",
    [
      "compose",
      "exec",
      "-T",
      "api",
      "python",
      "-c",
      SHIFT,
      deckId.replaceAll("-", ""),
      String(days),
    ],
    { cwd: "..", stdio: "pipe" },
  );
}

export const deckIdOf = (page: Page) => /decks\/([0-9a-f-]{36})/.exec(page.url())![1];

/** Un compte neuf, par le faux Google. Rend son pseudonyme. */
export async function signIn(
  page: Page,
  {
    email = `${crypto.randomUUID()}@example.com`,
    pseudonym = `p.${crypto.randomUUID().slice(0, 12)}`,
  } = {},
) {
  await page.goto("/api/auth/start");
  await page.getByLabel("Adresse e-mail").fill(email);
  await page.getByRole("button", { name: "Continuer" }).click();
  await page.getByLabel("J'ai 15 ans ou plus").check();
  await page.getByLabel("Pseudonyme").fill(pseudonym);
  await page.getByRole("button", { name: "Créer mon compte" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Decks");
  return pseudonym;
}

/** Une autre personne, avec un compte, dans son propre navigateur. */
export async function someoneElse(browser: Browser, email?: string) {
  const context = await browser.newContext({ locale: "fr-FR" });
  const page = await context.newPage();
  const pseudonym = await signIn(page, { email });
  return { page, pseudonym, leave: () => context.close() };
}

/** Depuis la page d'accès d'un objet. */
export async function share(page: Page, to: string, right?: string) {
  await page.getByLabel("Pseudonyme ou e-mail").fill(to);
  if (right) await page.getByLabel("Droit").selectOption(right);
  await page.getByRole("button", { name: "Partager" }).click();
  await expect(page.getByLabel("Pseudonyme ou e-mail")).toHaveValue("");
}

export const access = (page: Page, name: string) =>
  page.getByRole("listitem").filter({ hasText: name });

/** Le code d'installation de docker-compose.yml. Il ne sert qu'une fois par stack : aucun autre test
 * ne le saisit, sinon ce compte n'aurait pas le rôle. */
const INSTALL_CODE = process.env.INSTALL_CODE ?? "local-only-install-code";

/** L'administrateur de l'instance de test. Les tests qui tournent en même temps se partagent ce
 * compte : le premier le crée, et le premier saisit le code. */
export async function signInAsAdmin(page: Page) {
  await signInAsModeration(page);
  await page.goto("/me/administrator");
  const code = page.getByLabel("Code d'installation");
  const moderation = page.getByRole("link", { name: "Ouvrir la modération" });
  await expect(code.or(moderation)).toBeVisible();
  if (await code.isVisible()) {
    await code.fill(INSTALL_CODE);
    // Déjà nommé par un autre test entre-temps : le même écran.
    await page.getByRole("button", { name: "Devenir administrateur" }).click();
  }
  await expect(moderation).toBeVisible();
}

async function signInAsModeration(page: Page) {
  for (let attempt = 0; attempt < 3; attempt++) {
    await page.goto("/api/auth/start");
    await page.getByLabel("Adresse e-mail").fill("admin@example.com");
    await page.getByRole("button", { name: "Continuer" }).click();
    const heading = page.getByRole("heading", { level: 1 });
    await expect(heading).toHaveText(/Decks|Bienvenue/);
    if ((await heading.textContent()) === "Decks") return;
    await page.getByLabel("J'ai 15 ans ou plus").check();
    await page.getByLabel("Pseudonyme").fill("moderation");
    await page.getByRole("button", { name: "Créer mon compte" }).click();
    await expect(heading).not.toHaveText("Bienvenue");
    if ((await heading.textContent()) === "Decks") return;
  }
  throw new Error("admin sign-in failed");
}
