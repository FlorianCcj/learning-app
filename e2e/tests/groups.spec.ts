import { expect, expectReadable, signIn, someoneElse, test } from "./app.ts";

test("je crée un groupe avec une liste, on accepte, je nomme un modérateur qui invite @CA-82 @CA-43 @CA-83 @CA-46 @SB-preparer-sa-classe", async ({
  page,
  browser,
}) => {
  await signIn(page);
  const sam = await someoneElse(browser);
  const lea = await someoneElse(browser);

  await page.goto("/me");
  await page.getByRole("link", { name: "Groupes" }).click();
  await page.getByRole("link", { name: "Créer un groupe" }).click();
  await page.getByLabel("Nom du groupe").fill("élève-2nde");
  await page
    .getByLabel("Personnes à inviter")
    .fill(`${sam.pseudonym}\n${sam.pseudonym}\nnouveau@example.com\nn'importe quoi`);
  await page.getByRole("button", { name: "Voir l'aperçu" }).click();
  await expect(page.getByText("2 personnes seront invitées")).toBeVisible();
  await expect(page.getByText("doublon, ignoré")).toBeVisible();
  await expect(page.getByText("non reconnu, ignoré")).toBeVisible();
  await expectReadable(page);
  await page.getByRole("button", { name: "Créer le groupe" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("élève-2nde");
  const url = page.url();
  await expect(page.getByText("en attente")).toHaveCount(2);
  await expect(page.getByText("Personne n'a encore accepté.")).toBeVisible();

  // Sam retrouve l'invitation dans « Moi > Groupes » et choisit, rien n'est coché d'avance.
  await sam.page.goto("/me/groups");
  await expect(sam.page.getByText("vous invite dans le groupe « élève-2nde »")).toBeVisible();
  await expect(sam.page.getByRole("radio", { name: "Oui" })).not.toBeChecked();
  await expect(sam.page.getByRole("radio", { name: "Non" })).not.toBeChecked();
  await expectReadable(sam.page);
  await sam.page.getByRole("button", { name: "Accepter" }).click();
  await expect(sam.page.getByText("Dites si vous montrez votre nom")).toBeVisible();
  await sam.page.getByRole("radio", { name: "Non" }).check();
  await sam.page.getByRole("button", { name: "Accepter" }).click();
  await expect(sam.page.getByRole("heading", { level: 1 })).toHaveText("élève-2nde");
  await expect(sam.page.getByText("Inviter des personnes")).toHaveCount(0);
  await expectReadable(sam.page);

  await page.goto(url);
  await page.getByRole("button", { name: `Nommer @${sam.pseudonym} à la modération` }).click();
  await expect(
    page.getByRole("button", { name: `Retirer la modération de @${sam.pseudonym}` }),
  ).toBeVisible();

  await sam.page.reload();
  await sam.page.getByLabel("Personnes à inviter").fill(lea.pseudonym);
  await sam.page.getByRole("button", { name: "Inviter", exact: true }).click();
  await expect(sam.page.getByText("1 invitation envoyée.")).toBeVisible();

  await lea.page.goto("/notifications");
  await lea.page
    .getByRole("listitem")
    .filter({ hasText: "vous invite dans le groupe « élève-2nde »" })
    .getByRole("link", { name: "Ouvrir" })
    .click();
  await expect(lea.page.getByText("Une invitation vous attend dans ce groupe")).toBeVisible();
  await lea.page.getByRole("button", { name: "Refuser" }).click();
  await expect(
    lea.page.getByRole("heading", { name: "Cette page n'existe pas" }),
  ).toBeVisible();
  await page.reload();
  await expect(page.getByText("sans suite")).toBeVisible();
  await sam.leave();
  await lea.leave();
});
