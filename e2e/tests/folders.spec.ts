import {
  access,
  createCards,
  expect,
  expectReadable,
  share,
  signIn,
  someoneElse,
  test,
} from "./app.ts";

async function tag(page: import("@playwright/test").Page, name: string) {
  const dialog = page.getByRole("dialog");
  await page.getByRole("button", { name: "Étiquettes" }).first().click();
  await dialog.getByLabel("Nouvelles étiquettes").fill(name);
  await dialog.getByRole("button", { name: "Enregistrer" }).click();
  await expect(page.getByRole("link", { name })).toBeVisible();
}

test("je partage une étiquette : elle devient un dossier, puis je cesse de la partager @CA-31 @CA-33 @CA-35 @CA-36 @SB-partager-un-dossier", async ({
  page,
  browser,
}) => {
  await signIn(page, { pseudonym: `alice.${crypto.randomUUID().slice(0, 8)}` });
  await createCards(page, "Analyse", [["dérivée de x²", "2x"]]);
  await tag(page, "Maths");
  const sam = await someoneElse(browser);

  // Tant qu'elle n'est pas partagée, personne d'autre ne la voit.
  await page.getByRole("link", { name: "Maths" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Maths");
  const url = page.url();
  await sam.page.goto(url);
  await expect(
    sam.page.getByRole("heading", { name: "Cette page n'existe pas" }),
  ).toBeVisible();

  await page.getByRole("link", { name: "Partager l'étiquette" }).click();
  await expect(page.getByText("devient un dossier")).toBeVisible();
  await page.getByLabel("Pseudonyme ou e-mail").fill(sam.pseudonym);
  await page.getByLabel("Droit").selectOption("Édition");
  await page.getByRole("button", { name: "Partager" }).click();
  const confirm = page.getByRole("dialog");
  await expect(
    confirm.getByText("Accès à 1 élément, et à ce qui y sera rangé plus tard"),
  ).toBeVisible();
  await expectReadable(page);
  await confirm.getByRole("button", { name: "Partager" }).click();
  await expect(access(page, sam.pseudonym)).toBeVisible();

  // Pour Sam, le dossier porte le pseudonyme de son créateur.
  await sam.page.goto("/decks");
  const folder = sam.page.getByRole("link", { name: /· Maths/ });
  await expect(folder).toBeVisible();
  await folder.click();
  await expect(sam.page.getByRole("link", { name: "Analyse" })).toBeVisible();
  await expectReadable(sam.page);

  // Sam y range un deck à lui : il est partagé avec tous ceux du dossier.
  await createCards(sam.page, "Probas", [["P(A∪B)", "P(A)+P(B)−P(A∩B)"]]);
  await sam.page.getByRole("button", { name: "Ranger dans un dossier" }).click();
  const put = sam.page.getByRole("dialog");
  await expect(
    put.getByText("Le ranger, c'est le partager : 1 autre personne y aura accès."),
  ).toBeVisible();
  await put.getByRole("button", { name: "Ranger" }).click();
  await expect(sam.page.getByRole("link", { name: /· Maths/ })).toBeVisible();

  await page.goto(url);
  await expect(page.getByRole("link", { name: "Probas" })).toBeVisible();
  await expect(page.getByText(`rangé par @${sam.pseudonym}`)).toBeVisible();

  // Cesser de partager : Sam perd l'accès, et « Probas » sort du dossier.
  await page.getByText("Gérer le dossier").click();
  await page.getByRole("button", { name: "Cesser de partager" }).click();
  await expect(page.getByText("1 personne perd l'accès")).toBeVisible();
  await page.getByRole("dialog").getByRole("button", { name: "Cesser de partager" }).click();
  await expect(page.getByText("Vous seul pouvez")).toBeVisible();
  await expect(page.getByRole("link", { name: "Probas" })).toHaveCount(0);
  await expect(page.getByRole("link", { name: "Analyse" })).toBeVisible();

  await sam.page.goto(url);
  await expect(
    sam.page.getByRole("heading", { name: "Cette page n'existe pas" }),
  ).toBeVisible();
  await sam.page.goto("/notifications");
  await expect(sam.page.getByText(/Maths/).first()).toBeVisible();
  await sam.leave();
});

test("une étiquette sur un deck que je ne gère pas ne se partage pas @CA-32", async ({
  page,
  browser,
}) => {
  await signIn(page);
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  const sam = await someoneElse(browser);
  await page.getByRole("link", { name: "Partager" }).click();
  await share(page, sam.pseudonym, "Édition");

  await sam.page.goto("/decks");
  await sam.page.getByRole("link", { name: "Biologie" }).click();
  await tag(sam.page, "Bio");
  await sam.page.getByRole("link", { name: "Bio" }).click();
  await sam.page.getByRole("link", { name: "Partager l'étiquette" }).click();
  await expect(
    sam.page.getByText("vous ne gérez pas tout ce que porte cette étiquette"),
  ).toBeVisible();
  await expect(sam.page.getByLabel("Pseudonyme ou e-mail")).toHaveCount(0);
  await expectReadable(sam.page);
  await sam.page.getByRole("button", { name: "Retirer de l'étiquette : Biologie" }).click();
  await expect(sam.page.getByLabel("Pseudonyme ou e-mail")).toBeVisible();
  await sam.leave();
});

test("je suis un dossier : un deck qu'on y range entre dans mes révisions @CA-65 @CA-13 @SB-choisir-ce-que-je-revise", async ({
  page,
  browser,
}) => {
  await signIn(page);
  await createCards(page, "Analyse", [["dérivée de x²", "2x"]]);
  await tag(page, "Maths");
  const sam = await someoneElse(browser);
  await page.getByRole("link", { name: "Maths" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Maths");
  const url = page.url();
  await page.getByRole("link", { name: "Partager l'étiquette" }).click();
  await page.getByLabel("Pseudonyme ou e-mail").fill(sam.pseudonym);
  await page.getByRole("button", { name: "Partager" }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Partager" }).click();
  await expect(access(page, sam.pseudonym)).toBeVisible();

  await sam.page.goto(url);
  await expect(sam.page.getByText("Ce dossier n'est pas dans vos révisions.")).toBeVisible();
  await sam.page.getByRole("button", { name: "Ajouter à mes révisions" }).click();
  await expect(
    sam.page.getByText("et ceux qu'on y rangera, sont dans vos révisions"),
  ).toBeVisible();
  await expectReadable(sam.page);

  await createCards(page, "Probas", [["P(∅)", "0"]]);
  await page.getByRole("button", { name: "Ranger dans un dossier" }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Ranger" }).click();
  await expect(page.getByRole("link", { name: "Maths" })).toBeVisible();

  await sam.page.goto("/notifications");
  await expect(
    sam.page.getByText("a rangé « Probas » dans le dossier « Maths »"),
  ).toBeVisible();
  await sam.page
    .getByRole("listitem")
    .filter({ hasText: "a rangé « Probas »" })
    .getByRole("link", { name: "Ouvrir" })
    .click();
  await expect(sam.page.getByRole("heading", { level: 1 })).toHaveText("Probas");
  await expect(
    sam.page.getByRole("button", { name: "Retirer de mes révisions" }),
  ).toBeVisible();
  await sam.leave();
});

test("je sors mon deck du dossier d'une autre personne, sans avoir accès à ce dossier @CA-33", async ({
  page,
  browser,
}) => {
  await signIn(page);
  await createCards(page, "Secret", [["ADN", "noyau"]]);
  const url = page.url();
  const sam = await someoneElse(browser);
  const nina = await someoneElse(browser);
  await page.getByRole("link", { name: "Partager" }).click();
  await share(page, sam.pseudonym, "Gestion");

  await sam.page.goto(url);
  await tag(sam.page, "Labo");
  await sam.page.getByRole("link", { name: "Labo" }).click();
  await sam.page.getByRole("link", { name: "Partager l'étiquette" }).click();
  await sam.page.getByLabel("Pseudonyme ou e-mail").fill(nina.pseudonym);
  await sam.page.getByRole("button", { name: "Partager" }).click();
  await sam.page.getByRole("dialog").getByRole("button", { name: "Partager" }).click();
  await expect(access(sam.page, nina.pseudonym)).toBeVisible();

  await page.goto(`${url}/access`);
  await expect(page.getByRole("heading", { name: "Dossiers où il est rangé" })).toBeVisible();
  await expectReadable(page);
  await page.getByRole("button", { name: "Retirer du dossier : Labo" }).click();
  await expect(page.getByRole("heading", { name: "Dossiers où il est rangé" })).toHaveCount(0);

  await nina.page.goto(url);
  await expect(
    nina.page.getByRole("heading", { name: "Cette page n'existe pas" }),
  ).toBeVisible();
  await sam.leave();
  await nina.leave();
});
