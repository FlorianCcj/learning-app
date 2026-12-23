import { createCards, expect, expectReadable, test } from "./app.ts";

test("je m'inscris avec un mot de passe et retrouve mon deck ailleurs avec mon adresse @CA-54", async ({
  page,
  browser,
}) => {
  const email = `nina-${crypto.randomUUID()}@example.com`;
  const password = "quatre chats sur un toit";
  await createCards(page, "Biologie", [["ADN", "noyau"]]);

  await page.goto("/sign-in/new");
  await expect(page.getByLabel("J'ai 15 ans ou plus")).not.toBeChecked();
  await expectReadable(page);
  await page.getByLabel("J'ai 15 ans ou plus").check();
  await page.getByLabel("Pseudonyme").fill(`nina.${crypto.randomUUID().slice(0, 8)}`);
  await page.getByLabel("Adresse e-mail").fill(email);
  await page.getByLabel("Mot de passe", { exact: true }).fill(password);
  await page.getByRole("button", { name: "Créer mon compte" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Mes codes de secours");
  await page.getByRole("button", { name: "Continuer" }).click();
  await expect(page).toHaveURL(/\/decks\?added=1$/);

  const elsewhere = await browser.newContext({ locale: "fr-FR" });
  const other = await elsewhere.newPage();
  await other.goto("/sign-in");
  await expectReadable(other);
  await other.getByLabel("Pseudonyme ou adresse e-mail").fill(email.toUpperCase());
  await other.getByLabel("Mot de passe", { exact: true }).fill(password);
  await other.getByRole("button", { name: "Se connecter" }).click();
  await other.getByRole("link", { name: "Biologie" }).click();
  await expect(other.getByRole("heading", { level: 1 })).toHaveText("Biologie");
  await expect(other.getByText("ADN", { exact: true })).toBeVisible();
  await elsewhere.close();
});
