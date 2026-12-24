import {
  createCards,
  expect,
  expectReadable,
  signIn,
  signInAsAdmin,
  someoneElse,
  test,
} from "./app.ts";

// La modération montre une page introuvable à qui n'est pas administrateur ; republier sans
// accord est refusé.
test.use({ allowedErrors: /status of (404|422)/ });

test("je signale un deck public ; un administrateur le retire ; son créateur conteste une fois, sans savoir qui @CA-50 @CA-51 @CA-97 @CA-98", async ({
  page,
  browser,
}) => {
  await signIn(page);
  const name = `Signalé ${crypto.randomUUID().slice(0, 8)}`;
  await createCards(page, name, [["question", "réponse"]]);
  await page.getByRole("link", { name: "Publier" }).click();
  await page.getByRole("button", { name: "Publier" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(name);
  const deck = page.url();

  const sam = await someoneElse(browser);
  await sam.page.goto(deck);
  await sam.page.getByRole("link", { name: "Signaler" }).click();
  await expect(sam.page.getByText("même si le deck est à l'un d'eux")).toBeVisible();
  await sam.page.getByLabel("Motif").selectOption("copyright");
  await sam.page.getByLabel("Ce qui pose problème").fill("Copie d'un manuel");
  await expectReadable(sam.page);
  await sam.page.getByRole("button", { name: "Envoyer le signalement" }).click();
  await expect(sam.page.getByRole("heading", { level: 1 })).toHaveText("Mes signalements");
  const mine = sam.page.getByRole("listitem").filter({ hasText: name });
  await expect(mine.getByText("Envoyé")).toBeVisible();
  await mine.getByLabel("Ajouter un commentaire").fill("Page 12 surtout");
  await mine.getByRole("button", { name: "Envoyer le commentaire" }).click();
  await expect(mine.getByText("Page 12 surtout")).toBeVisible();

  // Sans être administrateur : pas de modération, API comprise.
  await page.goto("/moderation");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Cette page n'existe pas");
  expect((await page.request.get("/api/moderation/reports")).status()).toBe(403);

  const admin = await browser.newContext({ locale: "fr-FR" });
  const moderator = await admin.newPage();
  await signInAsAdmin(moderator);
  await moderator.goto("/me");
  await moderator.getByRole("link", { name: "Modération" }).click();
  const report = moderator.getByRole("listitem").filter({ hasText: name });
  // Seul au-dessus du commentaire : dans l'en-tête, il suit le motif et la date.
  await expect(report.getByText(`@${sam.pseudonym}`, { exact: true })).toBeVisible();
  await expect(report.getByText("Page 12 surtout")).toBeVisible();
  await expectReadable(moderator);
  await report.getByLabel("Motif du retrait").fill("Droit d'auteur");
  await report.getByRole("button", { name: "Retirer du catalogue" }).click();
  await expect(report.getByRole("button", { name: "Retirer du catalogue" })).toHaveCount(0);
  await expect(report.getByText("Motif : Droit d'auteur")).toBeVisible();

  await sam.page.reload();
  await expect(mine.getByText("Retiré du catalogue")).toBeVisible();

  await page.goto(deck);
  await expect(page.getByText("Motif : Droit d'auteur.")).toBeVisible();
  await expect(page.getByText(sam.pseudonym)).toHaveCount(0);
  await expect(page.getByText("Copie d'un manuel")).toHaveCount(0);
  await page.getByLabel("Contester le retrait").fill("C'est un cours personnel");
  await page.getByRole("button", { name: "Envoyer la contestation" }).click();
  await expect(page.getByText("Votre contestation a été envoyée.")).toBeVisible();
  await expect(page.getByLabel("Contester le retrait")).toHaveCount(0);
  await expectReadable(page);
  // Redevenu privé : le bouton propose de nouveau de publier.
  await page.getByRole("link", { name: "Publier" }).click();
  await page.getByRole("button", { name: "Publier" }).click();
  await expect(
    page.getByText("il faut l'accord de l'administration de l'instance"),
  ).toBeVisible();

  await moderator.reload();
  const removal = moderator.getByRole("listitem").filter({ hasText: name });
  await expect(removal.getByText("Contestation : C'est un cours personnel")).toBeVisible();
  await removal.getByRole("button", { name: "Autoriser la republication" }).click();
  await moderator
    .getByRole("dialog")
    .getByRole("button", { name: "Autoriser la republication" })
    .click();
  await expect(removal.getByText("Republication autorisée.")).toBeVisible();
  await page.getByRole("button", { name: "Publier" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(name);
  await admin.close();
  await sam.leave();
});
