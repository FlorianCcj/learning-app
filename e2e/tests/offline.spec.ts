import { createCards, expect, expectReadable, grade, showAnswer, startLearning, test } from "./app.ts";

const CARDS: [string, string][] = [
  ["the cell", "la cellule"],
  ["the tree", "l'arbre"],
  ["the leaf", "la feuille"],
];

// Le navigateur écrit lui-même ces lignes quand le réseau est coupé.
test.use({ allowedErrors: /ERR_INTERNET_DISCONNECTED|ERR_FAILED|Failed to fetch/ });

test("le réseau coupe : je continue, et mes notes partent à son retour @CA-71 @SB-reprendre-apres-une-absence-continuer-sans-reseau", async ({
  page,
  context,
}) => {
  await createCards(page, "Anglais", CARDS);
  await startLearning(page);
  await showAnswer(page).click();
  await grade(page, "Bien").click();
  await expect(page.getByText("the tree")).toBeVisible();

  await context.setOffline(true);
  await showAnswer(page).click();
  await grade(page, "À revoir").click();
  await expect(page.getByRole("status")).toContainText("1 note sera envoyée plus tard");
  await expectReadable(page);
  await showAnswer(page).click();
  await grade(page, "Bien").click();
  await expect(page.getByRole("status")).toContainText("2 notes seront envoyées plus tard");

  // La carte ratée revient dans la session ; l'app n'invente pas la date de son retour.
  await expect(page.getByText("the tree")).toBeVisible();
  await showAnswer(page).click();
  await expect(grade(page, "Bien")).not.toContainText("jour");
  await grade(page, "Bien").click();
  await expect(page.getByText("3 cartes révisées")).toBeVisible();
  await expect(page.getByRole("status")).toContainText("3 notes seront envoyées plus tard");

  await context.setOffline(false);
  await expect(page.getByRole("status")).toContainText("Vos notes sont enregistrées");
  await page.getByRole("button", { name: "Fermer" }).click();
  await expect(page.getByRole("status")).toBeEmpty();
  await page.getByRole("link", { name: "Revenir au deck" }).click();
  await page.getByRole("link", { name: "Réviser", exact: true }).last().click();
  await expect(page.getByText("Rien à réviser pour l'instant")).toBeVisible();
});

test("une note reçue dont la réponse se perd ne compte qu'une fois @CA-71", async ({ page }) => {
  await createCards(page, "Anglais", CARDS.slice(0, 2));
  await startLearning(page);
  const sent: string[] = [];
  await page.route("**/api/ratings", async (route) => {
    sent.push(route.request().postDataJSON().id);
    await route.fetch();
    await route.abort();
  });
  await showAnswer(page).click();
  await grade(page, "Bien").click();
  await expect(page.getByRole("status")).toContainText("1 note sera envoyée");
  await page.unroute("**/api/ratings");

  // Recharger la page ne perd rien : la note est gardée sur l'appareil.
  const again = page.waitForResponse("**/api/ratings");
  await page.reload();
  const answer = await again;
  expect(answer.status()).toBe(200);
  expect([...new Set([...sent, answer.request().postDataJSON().id])]).toHaveLength(1);
  await expect(page.getByRole("status")).toContainText("Vos notes sont enregistrées");
  await expect(page.getByText("1 nouvelle,")).toBeVisible();
});

test("sans réseau, j'annule ma dernière note et elle ne part pas en double @CA-71", async ({
  page,
  context,
}) => {
  await createCards(page, "Anglais", CARDS.slice(0, 2));
  await startLearning(page);
  await context.setOffline(true);
  await showAnswer(page).click();
  await grade(page, "Facile").click();
  await expect(page.getByText("the tree")).toBeVisible();
  await page.getByRole("button", { name: "Annuler la dernière note" }).click();
  await expect(page.getByText("the cell")).toBeVisible();
  await expect(page.getByRole("status")).toBeEmpty();

  const undone = page.waitForResponse((answer) => answer.request().method() === "DELETE");
  await context.setOffline(false);
  expect((await undone).status()).toBe(200);
  await page.goto("/decks");
  await page.getByRole("link", { name: "Anglais" }).click();
  await expect(page.getByText("2 nouvelles")).toBeVisible();
});

test("l'app s'installe sur l'écran d'accueil @CA-99", async ({ page, request }) => {
  await page.goto("/");
  const href = await page.locator("link[rel=manifest]").getAttribute("href");
  const manifest = await (await request.get(href!)).json();
  expect(manifest).toMatchObject({ name: "Learning App", display: "standalone", start_url: "/" });
  const icons = [
    ...manifest.icons.map((icon: { src: string }) => icon.src),
    await page.locator("link[rel=apple-touch-icon]").getAttribute("href"),
  ];
  for (const icon of icons) {
    const answer = await request.get(icon);
    expect([answer.status(), answer.headers()["content-type"]]).toEqual([200, "image/png"]);
  }
});
