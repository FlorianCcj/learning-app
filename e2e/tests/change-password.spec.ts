import { expect, expectReadable, test } from "./app.ts";

test("je change mon mot de passe, et mon autre appareil est déconnecté", async ({
  page,
  browser,
}) => {
  const email = `nina-${crypto.randomUUID()}@example.com`;
  const before = "quatre chats sur un toit";
  const after = "cinq chiens dans la cour";

  const codes = page.getByRole("listitem").filter({ hasText: /^[A-Z2-9]{4}(-[A-Z2-9]{4}){3}$/ });

  await page.goto("/sign-in/new");
  await page.getByLabel("J'ai 15 ans ou plus").check();
  await page.getByLabel("Pseudonyme").fill(`nina.${crypto.randomUUID().slice(0, 8)}`);
  await page.getByLabel("Adresse e-mail").fill(email);
  await page.getByLabel("Mot de passe", { exact: true }).fill(before);
  await page.getByRole("button", { name: "Créer mon compte" }).click();
  await expect(codes).toHaveCount(8);
  const given = await codes.allTextContents();
  await page.getByRole("button", { name: "Continuer" }).click();
  await expect(page).toHaveURL(/\/decks$/);

  const elsewhere = await browser.newContext({ locale: "fr-FR" });
  const other = await elsewhere.newPage();
  const signIn = async (password: string) => {
    await other.goto("/sign-in?next=/me/profile");
    await other.getByLabel("Pseudonyme ou adresse e-mail").fill(email);
    await other.getByLabel("Mot de passe", { exact: true }).fill(password);
    await other.getByRole("button", { name: "Se connecter" }).click();
    await expect(other).toHaveURL(/\/me\/profile$/);
  };
  await signIn(before);

  await page.goto("/me/profile");
  await page.getByRole("link", { name: "Changer mon mot de passe" }).click();
  await expect(page).toHaveURL(/\/me\/profile\/password$/);
  await expectReadable(page);
  await page.getByLabel("Mot de passe actuel", { exact: true }).fill(before);
  await page.getByLabel("Nouveau mot de passe", { exact: true }).fill(after);
  await page.getByRole("button", { name: "Changer mon mot de passe" }).click();
  await expect(page.getByRole("status").filter({ hasText: "changé" })).toBeVisible();
  // Les anciens codes de secours ne marchent plus : les nouveaux s'affichent à la place.
  await expect(codes).toHaveCount(8);
  expect((await codes.allTextContents()).filter((code) => given.includes(code))).toEqual([]);
  // Cet appareil garde son compte ; l'autre l'a perdu, et le profil le renvoie vers « Moi ».
  await page.goto("/me/profile");
  await expect(page).toHaveURL(/\/me\/profile$/);
  await other.goto("/me/profile");
  await expect(other).toHaveURL(/\/me$/);

  await signIn(after);
  await elsewhere.close();
});
