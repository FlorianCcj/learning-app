import { createDeck, expect, expectReadable, fillCard, test } from "./app.ts";

// CA-91 : `make test-e2e` démarre l'app avec `make up`, la commande de la documentation.
test(
  "je crée un deck et ses premières cartes sans compte",
  { tag: ["@CA-01", "@CA-91"] },
  async ({ page }) => {
    await createDeck(page, "Biologie · La cellule");

    await fillCard(page, "Où se trouve l'ADN ?", "Dans le noyau");
    await page.getByRole("button", { name: "Ajouter et continuer" }).click();
    await expect(page.getByRole("main").getByRole("status")).toContainText("1 carte");
    await expect(page.getByRole("textbox", { name: "Recto" })).toBeFocused();
    await expect(page.getByRole("textbox", { name: "Recto" })).toHaveValue("");
    await expect(page.getByRole("textbox", { name: "Verso" })).toHaveValue("");

    await fillCard(page, "Quel organite produit l'énergie ?", "La mitochondrie");
    await page.getByRole("button", { name: "Ajouter", exact: true }).click();

    await expect(page.getByRole("heading", { name: "Biologie · La cellule" })).toBeVisible();
    await expect(page.getByRole("main").getByRole("listitem")).toHaveText([
      /Où se trouve l'ADN \?.*Dans le noyau/s,
      /Quel organite produit l'énergie \?.*La mitochondrie/s,
    ]);

    await page.goto("/decks");
    const deck = page.getByRole("listitem").filter({ hasText: "Biologie · La cellule" });
    await expect(deck).toContainText("2 cartes");
    await deck.getByRole("link").click();
    await expect(page.getByText("Dans le noyau")).toBeVisible();
  },
);

test.describe("quelqu'un d'autre", () => {
  test.use({ allowedErrors: /status of 404/ });

  test("ne voit ni mon deck ni qu'il existe", { tag: "@CA-01" }, async ({ page, browser }) => {
    await createDeck(page, "Secret");
    await fillCard(page, "Question secrète", "Réponse secrète");
    await page.getByRole("button", { name: "Ajouter", exact: true }).click();
    await expect(page.getByText("Question secrète")).toBeVisible();
    const address = new URL(page.url()).pathname;
    const id = address.split("/").at(-1);

    const other = await (await browser.newContext()).newPage();
    for (const path of [address, `${address}/cards/new`]) {
      expect((await other.goto(path))?.status()).toBe(404);
      await expect(other.getByRole("heading", { name: "Cette page n'existe pas" })).toBeVisible();
    }
    await other.goto("/decks");
    await expect(other.getByText("Aucun deck pour l'instant.")).toBeVisible();

    for (const path of [`/api/decks/${id}`, `/api/decks/${id}/cards`]) {
      const answer = await other.request.get(path);
      expect([answer.status(), await answer.json()]).toEqual([404, { detail: "deck_not_found" }]);
    }
    const write = await other.request.post(`/api/decks/${id}/cards`, {
      data: { front: "Intrus", back: "Intrus" },
      headers: { origin: new URL(page.url()).origin },
    });
    expect(write.status()).toBe(404);
  });
});

test("le texte d'une carte s'affiche, il ne s'exécute pas", async ({ page }) => {
  const trap = `<img src=x onerror="window.trapped = true"><script>window.trapped = true</script>`;
  await createDeck(page, trap);
  await fillCard(page, trap, `[lien](javascript:window.trapped=true)\n  - retrait`);
  await page.getByRole("button", { name: "Ajouter", exact: true }).click();

  await expect(page.getByRole("heading", { name: trap })).toBeVisible();
  await expect(page.getByRole("main").getByRole("listitem").first()).toContainText(trap);
  expect(await page.evaluate(() => "trapped" in window)).toBe(false);
});

test.describe("une saisie refusée", () => {
  test.use({ allowedErrors: /status of 422|ERR_FAILED/ });

  test("dit quoi corriger et garde le texte", async ({ page }) => {
    await page.goto("/decks/new");
    const name = page.getByLabel("Nom");
    await page.getByRole("button", { name: "Créer" }).click();
    await expect(name).toHaveAccessibleDescription(/Donnez un nom/);
    await expect(name).toBeFocused();

    await name.fill("x".repeat(101));
    await page.getByRole("button", { name: "Créer" }).click();
    await expect(name).toHaveAccessibleDescription(/100 caractères/);
    await expect(name).toHaveValue("x".repeat(101));
    await expectReadable(page);

    await name.fill("Biologie");
    await page.getByRole("button", { name: "Créer" }).click();
    await page.getByRole("textbox", { name: "Recto" }).fill("ADN ?");
    await page.getByRole("button", { name: "Ajouter et continuer" }).click();
    await expect(page.getByRole("textbox", { name: "Verso" })).toHaveAccessibleDescription(/Écrivez le verso/);
    await expect(page.getByRole("textbox", { name: "Recto" })).toHaveValue("ADN ?");
  });

  test("garde aussi le texte quand le réseau coupe", async ({ page }) => {
    await createDeck(page, "Biologie");
    await fillCard(page, "ADN ?", "Dans le noyau");
    await page.route("**/api/**", (route) => route.abort());
    await page.getByRole("button", { name: "Ajouter et continuer" }).click();
    await expect(page.getByRole("alert").filter({ hasText: "connexion" })).toBeVisible();
    await expect(page.getByRole("textbox", { name: "Verso" })).toHaveValue("Dans le noyau");

    await page.unroute("**/api/**");
    await page.getByRole("button", { name: "Ajouter et continuer" }).click();
    await expect(page.getByRole("main").getByRole("status")).toContainText("1 carte");
  });
});

test("tout se fait au clavier", async ({ page }) => {
  await page.goto("/decks/new");
  await page.getByLabel("Nom").focus();
  await page.keyboard.type("Clavier");
  await page.keyboard.press("Enter");
  await expect(page.getByRole("textbox", { name: "Recto" })).toBeFocused();
  await page.keyboard.type("Recto au clavier");
  await page.keyboard.press("Tab");
  await page.keyboard.type("Verso au clavier");
  await page.keyboard.press("Tab");
  await page.keyboard.press("Enter");
  await expect(page.getByRole("main").getByRole("status")).toContainText("1 carte");
  await expect(page.getByRole("textbox", { name: "Recto" })).toBeFocused();
});

for (const [locale, decks, empty] of [
  ["fr-FR", "Decks", "Aucun deck pour l'instant."],
  ["en-GB", "Decks", "No deck yet."],
]) {
  test.describe(`en ${locale}`, () => {
    test.use({ locale });

    test("chaque écran est lisible par tous", async ({ page }) => {
      await page.goto("/decks");
      await expect(page.getByRole("heading", { name: decks })).toBeVisible();
      await expect(page.getByText(empty)).toBeVisible();
      await expectReadable(page);

      await page.goto("/decks/new");
      await expectReadable(page);
      await page.getByRole("textbox").fill("Anticonstitutionnellement".repeat(4));
      await page.keyboard.press("Enter");
      await page.waitForURL("**/cards/new");
      await expectReadable(page);

      await page.getByRole("textbox").first().fill("x".repeat(500));
      await page.getByRole("textbox").last().fill("Une réponse\nsur deux lignes");
      await page.getByRole("button").last().click();
      await expect(page.getByText("sur deux lignes")).toBeVisible();
      await expectReadable(page);

      await page.goto("/decks");
      await expect(page.getByRole("listitem")).toHaveCount(1);
      await expectReadable(page);
      await page.goto("/");
      await expectReadable(page);
    });
  });
}
