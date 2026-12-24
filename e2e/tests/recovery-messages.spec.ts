import type { Page } from "@playwright/test";
import { expect, someoneElse, test } from "./app.ts";

const SHAPE = /^[A-Z2-9]{4}(-[A-Z2-9]{4}){3}$/;
const codesOf = (page: Page) => page.getByRole("listitem").filter({ hasText: SHAPE });

/** Remplit et envoie « Créer un compte », sans attendre la suite. */
async function signUp(page: Page) {
  const id = crypto.randomUUID();
  const account = {
    pseudonym: `nina.${id.slice(0, 8)}`,
    email: `nina-${id}@example.com`,
    password: `quatre chats ${id}`,
  };
  await page.goto("/sign-in/new?next=/me/profile");
  await page.getByLabel("J'ai 15 ans ou plus").check();
  await page.getByLabel("Pseudonyme").fill(account.pseudonym);
  await page.getByLabel("Adresse e-mail").fill(account.email);
  await page.getByLabel("Mot de passe", { exact: true }).fill(account.password);
  await page.getByRole("button", { name: "Créer mon compte" }).click();
  return account;
}

async function copyCodes(page: Page) {
  await page.context().grantPermissions(["clipboard-read", "clipboard-write"]);
  await page.getByRole("button", { name: "Copier les codes" }).click();
  await expect(page.getByRole("button", { name: "Codes copiés" })).toBeVisible();
}

test("AC1 — déjà connecté avec un mot de passe, les deux écrans le disent et mènent à mes codes", async ({
  page,
  browser,
}) => {
  const screens = [
    { path: "/sign-in/new", button: "Créer mon compte" },
    { path: "/sign-in/recovery", button: "Retrouver mon compte" },
  ];
  const notice = (on: Page) => on.getByText("Vous êtes déjà connecté");
  const form = (on: Page, button: string) => on.getByRole("button", { name: button });

  // Sans compte, ou avec un compte sans mot de passe, donc sans codes : rien ne change.
  const google = await someoneElse(browser);
  for (const visitor of [page, google.page]) {
    for (const { path, button } of screens) {
      await visitor.goto(path);
      await expect(form(visitor, button)).toBeVisible();
      await expect(notice(visitor)).toHaveCount(0);
    }
  }
  await google.leave();

  await signUp(page);
  await expect(codesOf(page)).toHaveCount(8);
  await expect(notice(page)).toHaveCount(0);

  // Les codes sont perdus de vue : l'écran dit où les revoir, et le formulaire reste.
  await page.reload();
  for (const { path, button } of screens) {
    if (!page.url().includes(path)) await page.goto(path);
    await expect(form(page, button)).toBeVisible();
    await expect(notice(page)).toBeVisible();
    await page.getByRole("link", { name: "Mes codes de secours" }).click();
    await expect(page).toHaveURL(/\/me\/profile\/recovery-codes$/);
  }
});

test("AC2 — un code et un seul : l'erreur est sous le champ, et rien n'est envoyé", async ({
  page,
}) => {
  const { pseudonym } = await signUp(page);
  await expect(codesOf(page)).toHaveCount(8);
  const codes = await codesOf(page).allTextContents();
  await copyCodes(page);

  const sent: string[] = [];
  page.on("request", (request) => {
    if (new URL(request.url()).pathname === "/api/auth/recovery") sent.push(request.method());
  });
  const code = page.getByLabel("Code de secours");
  const send = async (type: () => Promise<void>) => {
    // Une page neuve à chaque fois : l'erreur vue est celle de cet envoi.
    await page.goto("/sign-in/recovery?next=/me/profile");
    await page.getByLabel("Pseudonyme ou adresse e-mail").fill(pseudonym);
    await page.getByLabel("Nouveau mot de passe", { exact: true }).fill("cinq chiens dans la cour");
    await type();
    await page.getByRole("button", { name: "Retrouver mon compte" }).click();
  };

  const refused: [string, () => Promise<void>][] = [
    [
      "toute la série, copiée puis collée",
      async () => {
        await code.focus();
        await page.keyboard.press("ControlOrMeta+v");
        // Le navigateur met la copie sur une ligne, avec ou sans espace entre les codes.
        await expect(code).toHaveValue(new RegExp(`${codes.join("\\s?")}$`));
      },
    ],
    ["un code coupé", () => code.fill(codes[0].slice(0, -1))],
    ["deux codes", () => code.fill(`${codes[0]} ${codes[1]}`)],
    ["rien", () => code.fill("")],
  ];
  for (const [what, type] of refused) {
    await send(type);
    await expect(code, what).toHaveAccessibleDescription(
      /Un seul code à la fois : 16 lettres et chiffres/,
    );
    await expect(code, what).toBeFocused();
    expect(sent, what).toEqual([]);
  }

  // Un bon code, tapé autrement qu'il n'est montré, passe toujours : seul cet envoi est parti.
  await send(() => code.fill(` ${codes[2].toLowerCase().replaceAll("-", " ")} `));
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Mes codes de secours");
  await expect(codesOf(page)).toHaveCount(8);
  expect(sent).toEqual(["POST"]);
});

test("AC3 — copier mes codes dit de les coller tout de suite, et la copie nomme l'app", async ({
  page,
}) => {
  await signUp(page);
  await expect(codesOf(page)).toHaveCount(8);
  const pasteNow = page.getByText("Collez-les maintenant");
  await expect(pasteNow).toHaveCount(0);

  await copyCodes(page);
  await expect(pasteNow).toBeVisible();
  // Un texte réservé aux lecteurs d'écran compte comme visible, mais on ne peut pas le pointer.
  await pasteNow.click({ trial: true, timeout: 5000 });

  // Rien d'autre que l'app et les codes : ni le pseudonyme, ni l'adresse.
  const copied = await page.evaluate(() => navigator.clipboard.readText());
  expect(copied.split("\n")).toEqual([
    "Learning App, codes de secours",
    ...(await codesOf(page).allTextContents()),
  ]);
});

test.describe("la réponse se perd", () => {
  test.use({ allowedErrors: /ERR_FAILED/ });

  test("AC5 — compte créé, réponse perdue : l'écran dit qu'il existe peut-être et mène à la connexion", async ({
    page,
    browser,
  }) => {
    const answers: number[] = [];
    await page.route("**/api/auth/sign-up", async (route) => {
      answers.push((await route.fetch()).status());
      // Le cookie de session était dans la réponse : il est perdu avec elle.
      await page.context().clearCookies();
      await route.abort();
    });
    const { pseudonym, password } = await signUp(page);
    const error = page.locator("form").getByRole("alert");
    await expect(error).toContainText("network");
    expect(answers).toEqual([201]);

    const signIn = async (on: Page) => {
      await on.getByLabel("Pseudonyme ou adresse e-mail").fill(pseudonym);
      await on.getByLabel("Mot de passe", { exact: true }).fill(password);
      await on.getByRole("button", { name: "Se connecter" }).click();
      await expect(on).toHaveURL(/\/me\/profile$/);
    };
    // Témoin : le compte existe vraiment, un autre navigateur l'ouvre.
    const elsewhere = await browser.newContext({ locale: "fr-FR" });
    const other = await elsewhere.newPage();
    await other.goto("/sign-in?next=/me/profile");
    await signIn(other);
    await elsewhere.close();

    await expect(error).toContainText("Votre compte est peut-être déjà créé");
    await expect(error).not.toContainText("Rien n'est enregistré");
    await page.getByRole("main").getByRole("link", { name: "Se connecter" }).click();
    await signIn(page);
  });
});
