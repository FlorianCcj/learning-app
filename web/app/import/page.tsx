import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Screen } from "@/components/screen";
import { getDecks, getInstance } from "../decks/data";
import { ImportFlow } from "./import-flow";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Import"))("title") };
}

/** `?deck=` : compléter ce deck. Sinon, la destination se choisit après l'aperçu. */
export default async function ImportPage({ searchParams }: PageProps<"/import">) {
  const [t, nav, decks, instance, { deck: asked }] = await Promise.all([
    getTranslations("Import"),
    getTranslations("Nav"),
    getDecks(),
    getInstance(),
    searchParams,
  ]);
  const deck = decks.find(({ id }) => id === asked);

  return (
    <Screen
      title={t("title")}
      back={
        deck
          ? { href: `/decks/${deck.id}`, label: deck.name }
          : { href: "/decks", label: nav("decks") }
      }
    >
      <ImportFlow decks={decks} deckId={deck?.id ?? null} maxMb={instance.import_max_mb} />
    </Screen>
  );
}
