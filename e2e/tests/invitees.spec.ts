import { expect, signIn, someoneElse, test } from "./app.ts";

test("des lignes seraient ignorées : l'aperçu s'ouvre d'abord, un second appui envoie @CA-43", async ({
  page,
  browser,
}) => {
  await signIn(page);
  const sam = await someoneElse(browser);
  const groups = async () => (await page.request.get("/api/groups")).json();
  const notYet = page.getByText("Rien n'est encore envoyé");
  const list = page.getByLabel("Personnes à inviter");
  const create = page.getByRole("button", { name: "Créer le groupe" });

  await page.goto("/groups/new");
  await page.getByLabel("Nom du groupe").fill("Terminale B");
  await list.fill(`${sam.pseudonym}\nn'importe quoi`);
  await create.click();
  await expect(notYet).toBeVisible();
  await expect(create).toBeFocused();
  expect(await groups()).toEqual([]);

  // La liste a changé : ce qui a été vu ne vaut plus.
  await list.fill(`${sam.pseudonym}\nn'importe quoi\nautre chose`);
  await expect(notYet).toHaveCount(0);
  await create.click();
  await expect(notYet).toBeVisible();
  expect(await groups()).toEqual([]);

  await create.click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Terminale B");
  const [group, ...others] = await groups();
  expect(others).toEqual([]);
  const { invitations } = await (await page.request.get(`/api/groups/${group.id}`)).json();
  expect(invitations.map(({ to }: { to: string }) => to)).toEqual([sam.pseudonym]);
  await sam.leave();
});
