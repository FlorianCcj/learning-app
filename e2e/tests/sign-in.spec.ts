import { execFileSync } from "node:child_process";
import type { Page } from "@playwright/test";
import { createCards, expect, expectReadable, grade, showAnswer, signIn, startLearning, test } from "./app.ts";

const signInLink = (page: Page) =>
  page.getByRole("main").getByRole("link", { name: "Se connecter", exact: true });
const fakeGoogle = (page: Page) => page.getByRole("link", { name: "Utiliser le faux Google" });

/** Le navigateur n'est pas revenu depuis tant de jours. */
async function awayFor(page: Page, days: number) {
  const session = (await page.context().cookies()).find(({ name }) => name === "session")!.value;
  const script = `
import os, sqlite3, sys
from hashlib import sha256
base = sqlite3.connect(os.environ["DATABASE_URL"].removeprefix("sqlite:///"), timeout=20)
base.execute("UPDATE sessions SET last_seen_at = strftime('%Y-%m-%d %H:%M:%f', last_seen_at, ?) WHERE token_hash = ?",
  ("-" + sys.argv[2] + " days", sha256(sys.argv[1].encode()).hexdigest()))
base.commit()`;
  execFileSync(
    "docker",
    ["compose", "exec", "-T", "api", "python", "-c", script, session, String(days)],
    { cwd: "..", stdio: "pipe" },
  );
}

test("je me connecte et retrouve mes decks et ma progression @CA-54 @SB-essayer-l-app-sans-compte-puis-se-connecter", async ({
  page,
}) => {
  await createCards(page, "Biologie", [
    ["ADN", "noyau"],
    ["ARN", "cytoplasme"],
  ]);
  await startLearning(page);
  await showAnswer(page).click();
  await grade(page, "Facile").click();
  await expect(page.getByText("ARN", { exact: true })).toBeVisible();

  await page.goto("/");
  await signInLink(page).click();
  await fakeGoogle(page).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Faux Google");
  await expectReadable(page);
  await page.getByLabel("Adresse e-mail").fill(`nina-${crypto.randomUUID()}@example.com`);
  await page.getByRole("button", { name: "Continuer" }).click();
  await page.getByLabel("J'ai 15 ans ou plus").check();
  await page.getByLabel("Pseudonyme").fill(`nina.${crypto.randomUUID().slice(0, 8)}`);
  await page.getByRole("button", { name: "Créer mon compte" }).click();

  await expect(page.getByText("1 deck de votre session sans compte a été ajouté")).toBeVisible();
  await page.getByRole("link", { name: "Biologie" }).click();
  await page.getByRole("link", { name: "Réviser" }).click();
  await page.getByRole("link", { name: "Apprendre" }).click();
  await page.getByRole("button", { name: "Apprendre" }).click();
  await expect(page.getByText("ARN", { exact: true })).toBeVisible();
});

test("sans l'âge ni un pseudonyme libre, aucun compte ; sans nom, si @CA-41 @CA-42 @SB-creer-son-compte-et-choisir-son-pseudonyme", async ({
  page,
  browser,
}) => {
  const taken = await signIn(page);
  const context = await browser.newContext();
  const other = await context.newPage();
  await other.goto("/api/auth/start");
  await other.getByLabel("Adresse e-mail").fill(`hugo-${crypto.randomUUID()}@example.com`);
  await other.getByRole("button", { name: "Continuer" }).click();
  await expect(other.getByRole("heading", { level: 1 })).toHaveText("Bienvenue");
  const age = other.getByLabel("J'ai 15 ans ou plus");
  await expect(age).not.toBeChecked();
  await expect(other.getByLabel("Pseudonyme")).toHaveValue("");
  await expect(other.getByRole("link", { name: /article 45/ })).toHaveAttribute("href", /legifrance/);
  await expectReadable(other);

  const create = other.getByRole("button", { name: "Créer mon compte" });
  await other.getByLabel("Pseudonyme").fill("hugo");
  await create.click();
  await expect(other.getByText("Il faut avoir 15 ans ou plus")).toBeVisible();
  await age.check();
  for (const [typed, reason] of [
    ["", "De 3 à 30 lettres"],
    [taken.toUpperCase(), "déjà pris"],
  ]) {
    await other.getByLabel("Pseudonyme").fill(typed);
    await create.click();
    await expect(other.getByLabel("Pseudonyme")).toHaveAccessibleDescription(new RegExp(reason));
    await expect(other.getByLabel("Pseudonyme")).toBeFocused();
  }
  await expectReadable(other);

  // Partie sans finir : toujours personne, donc pas de compte.
  await other.getByRole("link", { name: "Continuer sans compte" }).click();
  await other.goto("/me");
  await expect(signInLink(other)).toBeVisible();
  await context.close();
});

test("je me déconnecte, puis je reviens sur le même compte @CA-54", async ({ page }) => {
  const email = `lea-${crypto.randomUUID()}@example.com`;
  const pseudonym = await signIn(page, { email });
  await createCards(page, "Chimie", [["H", "hydrogène"]]);
  await page.goto("/me");
  await expect(page.getByText(`@${pseudonym}`)).toBeVisible();
  await expectReadable(page);
  await page.getByRole("button", { name: "Se déconnecter" }).click();
  await expect(signInLink(page)).toBeVisible();
  await page.goto("/decks");
  await expect(page.getByText("Chimie")).toBeHidden();

  await page.goto("/me");
  await signInLink(page).click();
  await fakeGoogle(page).click();
  await page.getByLabel("Adresse e-mail").fill(email);
  await page.getByRole("button", { name: "Continuer" }).click();
  await expect(page).toHaveURL(/\/me$/);
  await expect(page.getByText(`@${pseudonym}`)).toBeVisible();
});

test("une connexion abandonnée trop longtemps se recommence", async ({ page }) => {
  await page.goto("/sign-in/welcome");
  await expect(page.getByText("La connexion a pris trop de temps")).toBeVisible();
  await expectReadable(page);
});

test("sans compte, l'app dit une seule fois que tout tient au navigateur @CA-96", async ({
  page,
}) => {
  const told = page.getByText("Vos decks sont liés à ce navigateur");
  await page.goto("/decks");
  await expect(page.getByText("Aucun deck")).toBeVisible();
  await expect(told).toBeHidden();
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  await page.goto("/decks");
  await expect(told).toBeVisible();
  await expectReadable(page);
  await page.getByRole("button", { name: "Compris" }).click();
  await expect(told).toBeHidden();
  await page.reload();
  await expect(page.getByRole("link", { name: "Biologie" })).toBeVisible();
  await expect(told).toBeHidden();
});

test("sans compte, l'app prévient avant l'effacement et avant la limite de cartes @CA-96", async ({
  page,
}) => {
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  await awayFor(page, 25);
  await page.goto("/decks");
  await expect(page.getByText("ont failli être effacés")).toBeVisible();
  await expectReadable(page);

  await page.goto("/import");
  const content = Array.from({ length: 460 }, (_, n) => `question ${n};réponse ${n}`).join("\n");
  await page
    .getByLabel("Fichier")
    .setInputFiles({ name: "a.csv", mimeType: "text/csv", buffer: Buffer.from(content) });
  await page.getByLabel("Nom").fill("Gros");
  await page.getByRole("button", { name: "Importer", exact: true }).click();
  await expect(page.getByText("460 cartes créées")).toBeVisible();
  await page.goto("/decks");
  await expect(page.getByText("461 cartes sur 500 sans compte")).toBeVisible();
  await expect(signInLink(page)).toBeVisible();
});
