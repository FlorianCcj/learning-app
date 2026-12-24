import type { Page } from "@playwright/test";
import { expect, expectReadable, test } from "./app.ts";

const SHAPE = /^[A-Z2-9]{4}(-[A-Z2-9]{4}){3}$/;
const codesOf = (page: Page) => page.getByRole("listitem").filter({ hasText: SHAPE });

test("mot de passe oublié : un code de secours me rend mon compte, ailleurs", async ({
  page,
  browser,
}) => {
  const pseudonym = `nina.${crypto.randomUUID().slice(0, 8)}`;
  const after = "cinq chiens dans la cour";

  await page.goto("/sign-in/new?next=/me/profile");
  await page.getByLabel("J'ai 15 ans ou plus").check();
  await page.getByLabel("Pseudonyme").fill(pseudonym);
  await page.getByLabel("Adresse e-mail").fill(`nina-${crypto.randomUUID()}@example.com`);
  await page.getByLabel("Mot de passe", { exact: true }).fill("quatre chats sur un toit");
  await page.getByRole("button", { name: "Créer mon compte" }).click();
  await expect(codesOf(page)).toHaveCount(8);
  await expectReadable(page);

  await page.context().grantPermissions(["clipboard-read", "clipboard-write"]);
  await page.getByRole("button", { name: "Copier les codes" }).click();
  await expect(page.getByRole("button", { name: "Codes copiés" })).toBeVisible();
  // Sans la première ligne, qui nomme l'app.
  const [, ...copied] = (await page.evaluate(() => navigator.clipboard.readText())).split("\n");
  expect(copied).toEqual(await codesOf(page).allTextContents());
  await page.getByRole("button", { name: "Continuer" }).click();
  await expect(page).toHaveURL(/\/me\/profile$/);

  const elsewhere = await browser.newContext({ locale: "fr-FR" });
  const other = await elsewhere.newPage();
  await other.goto("/sign-in?next=/me/profile");
  await other.getByRole("link", { name: "Mot de passe oublié ?" }).click();
  await expectReadable(other);
  await other.getByLabel("Pseudonyme ou adresse e-mail").fill(pseudonym);
  await other.getByLabel("Code de secours").fill(copied[3].toLowerCase().replaceAll("-", " "));
  await other.getByLabel("Nouveau mot de passe", { exact: true }).fill(after);
  await other.getByRole("button", { name: "Retrouver mon compte" }).click();
  await expect(codesOf(other)).toHaveCount(8);
  const renewed = await codesOf(other).allTextContents();
  expect(renewed.filter((code) => copied.includes(code))).toEqual([]);
  await other.getByRole("button", { name: "Continuer" }).click();
  await expect(other).toHaveURL(/\/me\/profile$/);

  // Le premier navigateur a perdu le compte : le profil le renvoie vers « Moi ».
  await page.goto("/me/profile");
  await expect(page).toHaveURL(/\/me$/);

  await other.getByRole("link", { name: "Mes codes de secours" }).click();
  await other.getByLabel("Mot de passe actuel", { exact: true }).fill(after);
  await other.getByRole("button", { name: "Voir mes codes" }).click();
  await expect(codesOf(other)).toHaveText(renewed);
  await expectReadable(other);
  await elsewhere.close();
});
