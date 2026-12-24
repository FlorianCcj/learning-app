import { createCards, expect, expectReadable, grade, showAnswer, test } from "./app.ts";

test("je pose une étiquette sur un deck et sur une carte d'un autre, puis je révise ce thème @CA-49 @CA-95 @SB-trier-et-reviser-avec-une-etiquette", async ({
  page,
}) => {
  await createCards(page, "Biologie", [["ADN", "noyau"]]);
  const dialog = page.getByRole("dialog");
  await page.getByRole("button", { name: "Étiquettes" }).first().click();
  await expect(dialog.getByText("Vous seul pouvez les voir")).toBeVisible();
  await expectReadable(page);
  await dialog.getByLabel("Nouvelles étiquettes").fill("Partiel");
  await dialog.getByRole("button", { name: "Enregistrer" }).click();
  await expect(page.getByRole("link", { name: "Partiel" })).toBeVisible();

  // La même étiquette sur la carte : elle est déjà là par son deck.
  const card = page.getByRole("main").getByRole("listitem").filter({ hasText: "ADN" });
  await card.getByText("Actions").click();
  await card.getByRole("button", { name: "Étiquettes" }).click();
  await dialog.getByRole("checkbox", { name: "Partiel" }).check();
  await dialog.getByRole("button", { name: "Enregistrer" }).click();
  await expect(card.getByText("Partiel")).toBeVisible();

  await createCards(page, "Anglais", [
    ["cell", "cellule"],
    ["tree", "arbre"],
  ]);
  const cell = page.getByRole("main").getByRole("listitem").filter({ hasText: "cellule" });
  await cell.getByText("Actions").click();
  await cell.getByRole("button", { name: "Étiquettes" }).click();
  await dialog.getByRole("checkbox", { name: "Partiel" }).check();
  await dialog.getByRole("button", { name: "Enregistrer" }).click();
  // La fenêtre contient aussi « Partiel » : attendre qu'elle se ferme, une fois enregistré.
  await expect(dialog).toBeHidden();
  await expect(cell.getByText("Partiel")).toBeVisible();

  await page.goto("/decks");
  await page.getByRole("link", { name: "Partiel" }).click();
  await expect(page.getByText("2 nouvelles")).toBeVisible();
  await expectReadable(page);
  await page.getByRole("link", { name: "Réviser l'étiquette" }).click();
  await page.getByRole("button", { name: "Apprendre" }).click();
  await page.getByRole("button", { name: "Compris" }).click();
  for (const question of ["ADN", "cell"]) {
    await expect(page.getByText(question, { exact: true })).toBeVisible();
    await showAnswer(page).click();
    await grade(page, "Bien").click();
  }
  await expect(page.getByText("2 cartes révisées")).toBeVisible();

  await page.getByRole("link", { name: "Terminer" }).click();
  await page.getByText("Gérer l'étiquette").click();
  await page.getByLabel("Nom").fill("Examen");
  await page.getByRole("button", { name: "Renommer" }).click();
  await expect(page.getByRole("heading", { name: "Examen" })).toBeVisible();
  await page.getByRole("button", { name: "Supprimer l'étiquette" }).click();
  await dialog.getByRole("button", { name: "Supprimer l'étiquette" }).click();
  await expect(page.getByRole("link", { name: "Biologie" })).toBeVisible();
  await expect(page.getByRole("link", { name: "Examen" })).toHaveCount(0);
});

test("les étiquettes d'un fichier me sont proposées, et je peux les changer @CA-104", async ({
  page,
}) => {
  await page.goto("/import");
  const content =
    "#deck:Capitales\n#deck labels:à compléter\n#public tags:Géographie\n#tags:voyage\nItalie;Rome;europe sud\n";
  await page
    .getByLabel("Fichier")
    .setInputFiles({ name: "a.csv", mimeType: "text/csv", buffer: Buffer.from(content) });

  await expect(page.getByLabel("Étiquettes du deck")).toHaveValue("à compléter");
  await expect(page.getByLabel("Étiquettes publiques")).toHaveValue("Géographie");
  await expect(page.getByRole("checkbox", { name: /europe, sud/ })).toBeChecked();
  await expectReadable(page);
  await page.getByLabel("Étiquettes du deck").fill("à revoir, Europe");
  await page.getByRole("button", { name: "Importer", exact: true }).click();
  await page.getByRole("link", { name: "Ouvrir le deck" }).click();

  await expect(page.getByRole("link", { name: "à revoir" })).toBeVisible();
  const card = page.getByRole("main").getByRole("listitem").filter({ hasText: "Italie" });
  for (const name of ["voyage", "sud"]) await expect(card.getByText(name)).toBeVisible();
  await expect(page.getByText("Privé")).toBeVisible();
});
