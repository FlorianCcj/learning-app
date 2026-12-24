import { createCards, expect, expectReadable, grade, showAnswer, signIn, test } from "./app.ts";

test("je donne un lien de lecture : on révise sans compte, puis je le révoque @CA-68 @SB-essayer-l-app-sans-compte-puis-se-connecter", async ({
  page,
  browser,
}) => {
  await signIn(page);
  await createCards(page, "Analyse", [["dérivée de x²", "2x"]]);
  await page.getByRole("link", { name: "Partager" }).click();
  await page.getByLabel("Nombre de personnes au plus").fill("1");
  await page.getByRole("button", { name: "Créer un lien" }).click();
  await expect(page.getByText("Copiez-le maintenant")).toBeVisible();
  await expectReadable(page);
  const url = await page.getByLabel("Lien", { exact: true }).inputValue();
  await expect(page.getByText("Ouvert par 0 sur 1")).toBeVisible();

  const other = await browser.newContext({ locale: "fr-FR" });
  const someone = await other.newPage();
  await someone.goto(url);
  await expect(someone.getByRole("heading", { level: 1 })).toHaveText("Analyse");
  await expect(someone.getByRole("button", { name: "Modifier" })).toHaveCount(0);
  await someone.getByRole("link", { name: "Réviser" }).click();
  await someone.getByRole("button", { name: "Apprendre" }).click();
  await someone.getByRole("button", { name: "Compris" }).click();
  await showAnswer(someone).click();
  await grade(someone, "Bien").click();
  await expect(someone.getByText("1 carte révisée")).toBeVisible();

  // Le même navigateur revient : cela ne compte pas une seconde fois.
  await someone.goto(url);
  await expect(someone.getByRole("heading", { level: 1 })).toHaveText("Analyse");
  const third = await browser.newContext({ locale: "fr-FR" });
  const late = await third.newPage();
  await late.goto(url);
  await expect(
    late.getByText("déjà été ouvert par le nombre de personnes prévu"),
  ).toBeVisible();

  await page.reload();
  await expect(page.getByText("Ouvert par 1 sur 1")).toBeVisible();
  await page.getByRole("button", { name: "Révoquer" }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Révoquer" }).click();
  await expect(page.getByText("Ouvert par 1 sur 1")).toHaveCount(0);

  await someone.goto(url);
  await expect(someone.getByText("a été révoqué ou a pris fin")).toBeVisible();
  await other.close();
  await third.close();
});
