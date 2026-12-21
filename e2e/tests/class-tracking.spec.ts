import { createCards, expect, expectReadable, signIn, someoneElse, test } from "./app.ts";

test("j'enseigne à un groupe et je suis la classe ; l'élève le sait et peut arrêter @CA-76 @CA-77 @CA-78 @CA-79 @CA-103 @SB-suivre-sa-classe", async ({
  page,
  browser,
}) => {
  const teacher = await signIn(page);
  const [lea, hugo] = [await someoneElse(browser), await someoneElse(browser)];

  await page.goto("/groups/new");
  await page.getByLabel("Nom du groupe").fill("élève-2nde");
  await page.getByLabel("Personnes à inviter").fill(lea.pseudonym);
  await page.getByRole("button", { name: "Créer le groupe" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("élève-2nde");
  const group = page.url();
  await lea.page.goto("/me/groups");
  await lea.page.getByRole("radio", { name: "Non" }).check();
  await lea.page.getByRole("button", { name: "Accepter" }).click();
  await expect(lea.page.getByRole("heading", { level: 1 })).toHaveText("élève-2nde");

  await createCards(page, "Analyse", [
    ["dérivée", "pente"],
    ["primitive", "aire"],
  ]);
  await page.getByRole("link", { name: "Partager" }).click();
  await page.getByRole("button", { name: "Partager avec le groupe" }).click();
  await expect(page.getByText("Partagé avec le groupe « élève-2nde ».")).toBeVisible();
  await createCards(page, "Journal", [["secret", "à moi"]]);

  // Sans déclaration, pas de suivi ; la case n'est jamais cochée d'avance.
  await page.goto(group);
  const teaching = page.getByRole("checkbox", { name: "J'enseigne à ce groupe" });
  await expect(teaching).not.toBeChecked();
  await expect(page.getByRole("link", { name: "Ouvrir le suivi" })).toHaveCount(0);
  await teaching.check();
  await page.getByRole("link", { name: "Ouvrir le suivi" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Suivi de la classe");
  await expect(page.getByText("2 nouvelles · 0 fragiles · 0 acquises").first()).toBeVisible();
  await expect(page.getByText("Journal")).toHaveCount(0);
  await expectReadable(page);
  const tracking = page.url();

  await page.getByLabel("Nom ou pseudonyme").fill("zzz");
  await page.getByRole("button", { name: "Filtrer" }).click();
  await expect(page.getByText("Aucun élève montré")).toBeVisible();
  await page.getByLabel("Nom ou pseudonyme").fill(lea.pseudonym.slice(0, 6));
  await page.getByLabel("Part de cartes acquises").selectOption("moins de 50 % acquis");
  await page.getByRole("button", { name: "Filtrer" }).click();
  await expect(page.getByText("1 élève montré")).toBeVisible();
  await page.getByRole("link", { name: `Évolution de @${lea.pseudonym}` }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "Évolution semaine par semaine",
  );
  await expectReadable(page);

  // L'élève est prévenu, voit sa ligne et arrête le partage.
  await lea.page.goto("/notifications");
  await expect(
    lea.page.getByText(`@${teacher} enseigne au groupe « élève-2nde »`),
  ).toBeVisible();
  await lea.page.goto(group);
  await expect(lea.page.getByText(`visible de @${teacher}`)).toBeVisible();
  await expect(
    lea.page.getByText("Ce que voit la personne qui enseigne au groupe"),
  ).toBeVisible();
  await expectReadable(lea.page);
  await lea.page
    .getByRole("checkbox", { name: "Partager ma progression avec qui enseigne au groupe" })
    .uncheck();
  await expect(lea.page.getByText("ne partage pas")).toBeVisible();
  await page.goto(tracking);
  await expect(page.getByText("ne partage pas", { exact: true })).toBeVisible();
  await expect(page.getByText("1 ne partage pas, hors de l'ensemble")).toBeVisible();

  // Qui entre avec un code est prévenu avant d'entrer.
  await page.goto(group);
  await page.getByLabel("Nombre de jours").fill("7");
  await page.getByRole("checkbox", { name: "Valider chaque entrée" }).uncheck();
  await page.getByRole("button", { name: "Créer un lien et un code" }).click();
  const code = (await page.locator("span.font-head").first().textContent()) ?? "";
  await hugo.page.goto(`/join/${code}`);
  await expect(hugo.page.getByText(`visible de @${teacher}`)).toBeVisible();
  await expect(
    hugo.page.getByRole("checkbox", {
      name: "Partager ma progression avec qui enseigne au groupe",
    }),
  ).toBeChecked();
  await lea.leave();
  await hugo.leave();
});
