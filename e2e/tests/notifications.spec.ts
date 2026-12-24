import {
  access,
  createCards,
  expect,
  expectReadable,
  grade,
  share,
  showAnswer,
  signIn,
  someoneElse,
  startLearning,
  test,
} from "./app.ts";

const row = (page: Parameters<typeof access>[0], text: string | RegExp) =>
  page.getByRole("main").getByRole("listitem").filter({ hasText: text });

test("une cloche, un historique, et un texte qui reste quand l'accès part @CA-84 @CA-48 @SB-choisir-ses-notifications", async ({
  page,
  browser,
}) => {
  const me = await signIn(page);
  const friend = await someoneElse(browser);
  const bell = friend.page.getByRole("link", { name: /^Notifications/ });
  await expect(bell).toHaveAccessibleName("Notifications");
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  const deck = page.url();
  await page.getByRole("link", { name: "Partager" }).click();
  await share(page, friend.pseudonym);
  await friend.page.goto(deck);
  await startLearning(friend.page);
  await showAnswer(friend.page).click();
  await grade(friend.page, "Facile").click();
  await expect(friend.page.getByText(/Session terminée|terminé/i).first()).toBeVisible();

  await friend.page.goto("/decks");
  await expect(bell).toContainText("1 non lue");
  await bell.click();
  await expect(row(friend.page, `@${me} vous partage « Biologie » en lecture.`)).toBeVisible();
  await expectReadable(friend.page);
  await friend.page.getByRole("button", { name: "Marquer comme lue" }).click();
  await expect(friend.page.getByText("Rien de nouveau.")).toBeVisible();
  await expect(bell).toHaveAccessibleName("Notifications");

  await access(page, friend.pseudonym).getByRole("button", { name: "Retirer" }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Retirer" }).click();
  await expect(access(page, friend.pseudonym)).toBeHidden();

  await friend.page.getByRole("link", { name: "Voir l'historique" }).click();
  await expect(row(friend.page, "Vous n'avez plus accès à « Biologie ».")).toBeVisible();
  const old = row(friend.page, "vous partage");
  await expect(old).toContainText("Vous n'y avez plus accès");
  await expect(old.getByRole("link")).toHaveCount(0);
  await friend.page.getByLabel("Type").selectOption("Accès perdu");
  await expect(old).toBeHidden();
  await expect(row(friend.page, "Vous n'avez plus accès")).toBeVisible();
  await friend.page.getByLabel("Type").selectOption("Tous");
  await friend.page.getByLabel("Non lues seulement").check();
  await expect(row(friend.page, "Vous n'avez plus accès")).toBeVisible();
  await expect(old).toBeHidden();
  await expectReadable(friend.page);

  // L'accès revient, la progression aussi.
  await share(page, friend.pseudonym);
  await friend.page.goto(deck);
  await friend.page.getByText("Actions").click();
  await expect(friend.page.getByRole("button", { name: "Remettre à zéro" })).toBeVisible();
  await friend.leave();
});

test("je choisis mes notifications ; certaines restent activées @CA-23", async ({
  page,
  browser,
}) => {
  await signIn(page);
  await page.getByRole("link", { name: "Réglages" }).first().click();
  await page.getByRole("link", { name: "Choisir mes notifications" }).click();
  const imposed = page.getByRole("switch", { name: "Transmission d'un deck" });
  await expect(imposed).toBeChecked();
  await expect(imposed).toBeDisabled();
  await expect(page.getByText("Toujours activée")).toBeHidden();
  await expectReadable(page);
  await page.getByRole("button", { name: "Information : Transmission d'un deck" }).focus();
  await page.keyboard.press("Enter");
  await expect(page.getByText(/Toujours activée.*Sans réponse de votre part/)).toBeVisible();
  const saved = page.waitForResponse((response) => response.request().method() === "PUT");
  await page.getByRole("switch", { name: "Partage reçu" }).uncheck();
  expect((await saved).status()).toBe(204);
  await page.reload();
  await expect(page.getByRole("switch", { name: "Partage reçu" })).not.toBeChecked();

  const friend = await someoneElse(browser);
  await createCards(friend.page, "Histoire", [["1789", "Révolution"]]);
  await friend.page.getByRole("link", { name: "Partager" }).click();
  const pseudonym = await myPseudonym(page);
  await share(friend.page, pseudonym);
  await page.goto("/notifications/history");
  await expect(page.getByText("Aucune notification ici.")).toBeVisible();
  await friend.leave();
});

async function myPseudonym(page: Parameters<typeof access>[0]) {
  await page.goto("/me");
  return (await page.getByRole("main").getByText(/^@/).innerText()).slice(1);
}

test("je signale une erreur pendant la révision, on la corrige, je le sais @CA-75 @SB-signaler-une-erreur-dans-une-carte", async ({
  page,
  browser,
}) => {
  await signIn(page);
  const friend = await someoneElse(browser);
  await createCards(page, "Biologie", [["ADN", "novau"]]);
  const deck = page.url();
  await page.getByRole("link", { name: "Partager" }).click();
  await share(page, friend.pseudonym);

  await friend.page.goto(deck);
  await startLearning(friend.page);
  await friend.page.getByText("Actions").click();
  await friend.page.getByRole("button", { name: "Signaler une erreur" }).click();
  await expectReadable(friend.page);
  await friend.page.getByLabel("Votre message").fill("On écrit noyau.");
  await friend.page.getByRole("button", { name: "Envoyer" }).click();
  await expect(friend.page.getByText("Message envoyé.")).toBeVisible();

  await page.goto("/notifications");
  const received = row(page, `@${friend.pseudonym} signale une erreur dans la carte « ADN ».`);
  await received.getByRole("link", { name: "Ouvrir" }).click();
  await expect(page.getByText("On écrit noyau.")).toBeVisible();
  await expectReadable(page);
  await page.getByRole("button", { name: "Modifier", exact: true }).click();
  await page.getByRole("dialog").getByRole("textbox", { name: "Verso" }).fill("noyau");
  await page.getByRole("dialog").getByRole("button", { name: "Enregistrer" }).click();
  await expect(page.getByText("C'est traité.")).toBeVisible();

  await friend.page.goto("/notifications");
  await expect(row(friend.page, /a corrigé la carte « ADN »/)).toBeVisible();
  await friend.leave();
});
