import { createCards, expect, expectReadable, test } from "./app.ts";

const html = "html";

test("je choisis un style et un mode, gardés au rechargement @CA-62 @SB-choisir-son-style", async ({
  page,
}) => {
  await page.goto("/me");
  await page.getByRole("main").getByRole("link", { name: "Réglages" }).click();
  await page.getByRole("radio", { name: "Cahier" }).check();
  await page.getByRole("radio", { name: "Sombre" }).check();
  await expect(page.locator(html)).toHaveAttribute("data-style", "cahier");
  await expectReadable(page);
  await page.reload();
  await expect(page.getByRole("radio", { name: "Cahier" })).toBeChecked();
});

test.describe("au rechargement", () => {
  // Les scripts du site sont coupés exprès : seul celui de la page a pu poser le thème.
  test.use({ allowedErrors: /ERR_FAILED/ });

  test("le tableau noir est là dès le premier affichage @CA-62", async ({ page }) => {
  await page.goto("/me/settings");
  await page.getByRole("radio", { name: "Cahier" }).check();
  await page.getByRole("radio", { name: "Sombre" }).check();
  await page.addInitScript(() => {
    new PerformanceObserver((list) => {
      const { style, theme } = document.documentElement.dataset;
      if (list.getEntries().length) sessionStorage.setItem("painted", `${style} ${theme}`);
    }).observe({ type: "paint", buffered: true });
  });
  await page.route("**/_next/static/**/*.js", (route) => route.abort());
  await page.reload({ waitUntil: "domcontentloaded" });
  await expect
    .poll(() => page.evaluate(() => sessionStorage.getItem("painted")))
    .toBe("cahier dark");
  });
});

test("en mode Système, l'app suit le système @CA-62", async ({ page }) => {
  await page.emulateMedia({ colorScheme: "light" });
  await page.goto("/me/settings");
  await expect(page.locator(html)).toHaveAttribute("data-theme", "light");
  await page.emulateMedia({ colorScheme: "dark" });
  await expect(page.locator(html)).toHaveAttribute("data-theme", "dark");
  await page.getByRole("radio", { name: "Clair" }).check();
  await expect(page.locator(html)).toHaveAttribute("data-theme", "light");
});

for (const [locale, title] of [
  ["fr-CA", "Réglages"],
  ["en-GB", "Settings"],
  ["de-DE", "Settings"],
]) {
  test.describe(`navigateur en ${locale}`, () => {
    test.use({ locale });
    test("l'app suit la langue du navigateur @CA-57 @SB-changer-de-langue", async ({ page }) => {
      await page.goto("/me/settings");
      await expect(page.getByRole("heading", { level: 1 })).toHaveText(title);
      await expect(page.locator(html)).toHaveAttribute("lang", locale.startsWith("fr") ? "fr" : "en");
    });
  });
}

test("je passe en anglais : mes cartes ne changent pas, mon choix reste @CA-57", async ({
  page,
}) => {
  await createCards(page, "Biologie", [["Où est l'ADN ?", "Dans le noyau"]]);
  const deck = page.url();
  await page.goto("/me/settings");
  await page.getByRole("radio", { name: "English" }).check();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Settings");

  await page.goto(deck);
  await expect(page.getByRole("link", { name: "Review", exact: true }).last()).toBeVisible();
  await expect(page.getByText("Où est l'ADN ?")).toBeVisible();
});

test("les réglages donnent la version du site, la même que celle de l'API @CA-100", async ({
  page,
  request,
}) => {
  const { version, commit } = await (await request.get("/api/version")).json();
  await page.goto("/me/settings");
  await expect(page.getByText(`Version ${version}`)).toContainText(commit);
});
