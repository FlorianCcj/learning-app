import type { Browser, Page } from "@playwright/test";
import { createCards, deckIdOf, expect, expectReadable, signIn, test } from "./app.ts";

// Des refus sont provoqués exprès : le navigateur les écrit dans la console.
test.use({ allowedErrors: /status of 4(04|22)/ });

/** Une autre personne, dans son propre navigateur. */
async function someoneElse(browser: Browser, email?: string) {
  const context = await browser.newContext({ locale: "fr-FR" });
  const page = await context.newPage();
  const pseudonym = await signIn(page, { email });
  return { page, pseudonym, leave: () => context.close() };
}

async function share(page: Page, to: string, right?: string) {
  await page.getByLabel("Pseudonyme ou e-mail").fill(to);
  if (right) await page.getByLabel("Droit").selectOption(right);
  await page.getByRole("button", { name: "Partager" }).click();
}

const access = (page: Page, name: string) => page.getByRole("listitem").filter({ hasText: name });

test("je partage un deck, la personne le révise sans pouvoir le modifier @CA-13 @CA-14 @CA-45 @SB-partager-un-deck-avec-une-camarade", async ({
  page,
  browser,
}) => {
  const me = await signIn(page);
  const friend = await someoneElse(browser);
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  const deck = deckIdOf(page);
  await page.getByRole("link", { name: "Partager" }).click();
  await expectReadable(page);
  await share(page, "personne_de_ce_nom");
  await expect(page.getByLabel("Pseudonyme ou e-mail")).toHaveAccessibleDescription(/Aucune personne/);
  await share(page, `@${friend.pseudonym}`);
  await expect(page.getByText(`Partagé avec @${friend.pseudonym}`)).toBeVisible();
  await expect(access(page, friend.pseudonym)).toContainText("Lecture");
  await expect(page.getByRole("main")).not.toContainText("example.com");
  await expectReadable(page);

  await friend.page.goto("/review");
  await expect(friend.page.getByText("Biologie")).toBeHidden();
  await friend.page.goto("/decks");
  await expect(friend.page.getByText(`de @${me} · Lecture`)).toBeVisible();
  await friend.page.getByRole("link", { name: "Biologie" }).click();
  await expect(friend.page.getByRole("link", { name: "Ajouter des cartes" })).toBeHidden();
  await expect(friend.page.getByRole("link", { name: "Partager" })).toBeHidden();
  await friend.page.getByText("Actions").click();
  await expect(friend.page.getByRole("button", { name: "Suspendre" })).toBeVisible();
  await expect(friend.page.getByRole("button", { name: "Modifier" })).toBeHidden();
  await expect(friend.page.getByRole("button", { name: "Supprimer" })).toBeHidden();
  await friend.page.getByRole("button", { name: "Ajouter à mes révisions" }).click();
  await expect(friend.page.getByRole("button", { name: "Retirer de mes révisions" })).toBeVisible();
  await expectReadable(friend.page);
  await friend.page.goto("/review");
  await expect(friend.page.getByRole("link", { name: "Biologie" })).toBeVisible();
  const origin = new URL(page.url()).origin;
  const refused = await friend.page.request.post(`/api/decks/${deck}/cards`, {
    headers: { origin },
    data: { front: "Q", back: "R" },
  });
  expect(refused.status()).toBe(403);

  await access(page, friend.pseudonym).getByRole("button", { name: "Retirer" }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Retirer" }).click();
  await expect(access(page, friend.pseudonym)).toBeHidden();
  const gone = await friend.page.goto(`/decks/${deck}`);
  expect(gone!.status()).toBe(404);
  await friend.leave();
});

test("je partage avec une adresse : elle attend sa première connexion @CA-40", async ({
  page,
  browser,
}) => {
  await signIn(page);
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  await page.getByRole("link", { name: "Partager" }).click();
  const email = `nina-${crypto.randomUUID()}@example.com`;
  await share(page, email, "Édition");
  await expect(page.getByText("Partage enregistré. Si cette adresse")).toBeVisible();
  await expect(access(page, email)).toContainText("en attente");
  await expectReadable(page);

  const nina = await someoneElse(browser, email);
  await nina.page.getByRole("link", { name: "Biologie" }).click();
  await nina.page.getByRole("link", { name: "Ajouter des cartes" }).click();
  await expect(nina.page.getByRole("textbox", { name: "Recto" })).toBeFocused();
  await page.reload();
  await expect(access(page, nina.pseudonym)).toContainText("Édition");
  await expect(page.getByText(email)).toBeHidden();
  await nina.leave();
});

test("je change de pseudonyme : les autres voient le nouveau @CA-44", async ({ page, browser }) => {
  await signIn(page);
  const friend = await someoneElse(browser);
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  await page.getByRole("link", { name: "Partager" }).click();
  await share(page, friend.pseudonym);
  await expect(access(page, friend.pseudonym)).toBeVisible();

  await page.goto("/me");
  await page.getByRole("link", { name: "Modifier mon profil" }).click();
  await page.getByLabel("Pseudonyme").fill(friend.pseudonym);
  await page.getByRole("button", { name: "Enregistrer" }).click();
  await expect(page.getByLabel("Pseudonyme")).toHaveAccessibleDescription(/déjà pris/);
  await expectReadable(page);
  const renamed = `n.${crypto.randomUUID().slice(0, 12)}`;
  await page.getByLabel("Pseudonyme").fill(renamed);
  await page.getByRole("button", { name: "Enregistrer" }).click();
  await expect(page.getByText(`@${renamed}`)).toBeVisible();
  await friend.page.goto("/decks");
  await expect(friend.page.getByText(`de @${renamed}`)).toBeVisible();
  await friend.leave();
});

test("sans compte, l'app propose de se connecter pour partager", async ({ page }) => {
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  await page.getByRole("link", { name: "Partager" }).click();
  await expect(page.getByRole("link", { name: "Se connecter avec Google" })).toBeVisible();
  await expectReadable(page);
});
