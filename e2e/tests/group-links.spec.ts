import { expect, expectReadable, signIn, someoneElse, test } from "./app.ts";

test("j'affiche un code en classe, les élèves entrent après validation, sur une seule page @CA-66 @CA-67 @CA-81 @CA-39 @SB-entrer-dans-la-classe", async ({
  page,
  browser,
}) => {
  await signIn(page);
  const [lea, hugo] = [await someoneElse(browser), await someoneElse(browser)];

  await page.goto("/groups/new");
  await page.getByLabel("Nom du groupe").fill("élève-2nde");
  await page.getByRole("button", { name: "Créer le groupe" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("élève-2nde");
  await page.getByLabel("Nombre maximal de personnes").fill("30");
  await page.getByLabel("Nombre de jours").fill("7");
  await page.getByRole("button", { name: "Créer un lien et un code" }).click();
  await expect(page.getByText("avec validation")).toBeVisible();
  await expect(page.getByText("aucune utilisation sur 30")).toBeVisible();
  const code = (await page.locator("span.font-head").first().textContent()) ?? "";
  expect(code).toMatch(/^[A-Z2-9]{4}-[A-Z2-9]{4}$/);
  await expectReadable(page);

  // Un code faux ne dit rien du groupe.
  await lea.page.goto("/me/groups");
  await lea.page.getByRole("link", { name: "Entrer avec un code" }).click();
  await lea.page.getByLabel("Code du groupe").fill("ABCD-EFGH");
  await lea.page.getByRole("button", { name: "Valider le code" }).click();
  await expect(lea.page.getByText("Ce code n'est pas valable")).toBeVisible();
  await expect(lea.page.getByText("élève-2nde")).toHaveCount(0);

  await lea.page.getByLabel("Code du groupe").fill(code.toLowerCase());
  await lea.page.getByRole("button", { name: "Valider le code" }).click();
  await expect(lea.page.getByRole("heading", { name: "élève-2nde" })).toBeVisible();
  await expect(lea.page.getByRole("radio", { name: "Oui" })).not.toBeChecked();
  await expect(lea.page.getByRole("radio", { name: "Non" })).not.toBeChecked();
  await expectReadable(lea.page);
  await lea.page.getByRole("radio", { name: "Non" }).check();
  await lea.page.getByRole("button", { name: "Demander à entrer" }).click();
  await expect(lea.page.getByText("Votre demande attend l'accord")).toBeVisible();

  await hugo.page.goto(`/join/${code}`);
  await expect(hugo.page.getByRole("heading", { name: "élève-2nde" })).toBeVisible();
  await hugo.page.getByRole("radio", { name: "Non" }).check();
  await hugo.page.getByRole("button", { name: "Demander à entrer" }).click();
  await expect(hugo.page.getByText("Votre demande attend l'accord")).toBeVisible();

  await page.reload();
  await expect(page.getByText("2 demandes à valider")).toBeVisible();
  await expect(page.getByText("2 utilisations sur 30")).toBeVisible();
  await page.getByRole("button", { name: `Refuser @${hugo.pseudonym}` }).click();
  await expect(page.getByText("1 demande à valider")).toBeVisible();
  await page.getByRole("button", { name: `Faire entrer @${lea.pseudonym}` }).click();
  await expect(page.getByText("1 utilisation sur 30")).toBeVisible();
  await expect(page.getByText(`@${lea.pseudonym}`)).toBeVisible();

  await page.getByRole("button", { name: "Révoquer" }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Révoquer" }).click();
  // Le lien a disparu : la révocation est enregistrée.
  await expect(page.getByText("1 utilisation sur 30")).toHaveCount(0);
  await hugo.page.reload();
  await expect(hugo.page.getByText("Ce code n'est pas valable")).toBeVisible();
  await lea.leave();
  await hugo.leave();
});
