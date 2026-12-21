import { createCards, expect, expectReadable, grade, showAnswer, test } from "./app.ts";

const inDays = (days: number) =>
  new Date(Date.now() - 2 * 3_600_000 + days * 86_400_000).toISOString().slice(0, 10);

test("je prépare un examen : la charge par jour, puis rien après la date @CA-12 @SB-choisir-comment-je-revise", async ({
  page,
}) => {
  const cards = Array.from({ length: 4 }, (_, n): [string, string] => [`Q${n}`, `R${n}`]);
  await createCards(page, "Biologie", cards);
  await page.goto("/review");
  await page.getByRole("link", { name: "Préparer un examen" }).click();

  await page.getByRole("button", { name: "Créer l'examen" }).click();
  await expect(page.getByText("Donnez la date de l'examen")).toBeVisible();
  await page.getByLabel("Nom").fill("Partiel de biologie");
  await page.getByLabel("Date de l'examen").fill(inDays(2));
  await page.getByRole("checkbox", { name: "Biologie" }).check();
  await expect(page.getByText("4 cartes en 2 jours : environ 2 nouvelles")).toBeVisible();
  await expectReadable(page);
  await page.getByRole("button", { name: "Créer l'examen" }).click();

  await expect(page.getByRole("heading", { name: "Partiel de biologie" })).toBeVisible();
  await expect(page.getByText("Dans 2 jours")).toBeVisible();
  await expect(page.getByText("Aujourd'hui : 2 nouvelles, 0 à revoir")).toBeVisible();
  await expectReadable(page);
  await page.getByRole("link", { name: "Réviser" }).last().click();
  await page.getByRole("button", { name: "Compris" }).click();
  for (let card = 0; card < 2; card++) {
    await showAnswer(page).click();
    await grade(page, "Facile").click();
  }
  await expect(page.getByText("2 cartes révisées")).toBeVisible();
  await expect(page.getByText("Prochaines cartes : 2 cartes demain")).toBeVisible();
  await page.getByRole("link", { name: "Terminer" }).click();
  await expect(page.getByText("2 cartes vues sur 4")).toBeVisible();
  await expect(page.getByText("Terminé pour aujourd'hui")).toBeVisible();

  await page.getByRole("button", { name: "Supprimer l'examen" }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Supprimer l'examen" }).click();
  await expect(page.getByRole("heading", { name: "Examens" })).toBeVisible();
  await expect(page.getByText("Partiel de biologie")).toHaveCount(0);
});

test("loin de l'examen, une carte sue est annoncée avant la date @CA-12", async ({ page }) => {
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  await page.goto("/exams/new");
  await page.getByLabel("Nom").fill("Partiel");
  await page.getByLabel("Date de l'examen").fill(inDays(5));
  await page.getByRole("checkbox", { name: "Biologie" }).check();
  await page.getByRole("button", { name: "Créer l'examen" }).click();
  await page.getByRole("heading", { name: "Partiel" }).waitFor();
  await page.getByRole("link", { name: "Réviser" }).last().click();
  await page.getByRole("button", { name: "Compris" }).click();
  await showAnswer(page).click();

  await expect(grade(page, "Facile")).toContainText("avant l'examen");
  await expect(grade(page, "Difficile")).toContainText("1 jour");
});
