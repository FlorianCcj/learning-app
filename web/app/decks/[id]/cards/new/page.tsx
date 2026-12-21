import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Screen } from "@/components/screen";
import { getDeck } from "../../../data";
import { CardForm } from "./card-form";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("NewCard"))("title") };
}

export default async function NewCardPage({ params }: PageProps<"/decks/[id]/cards/new">) {
  const deck = await getDeck((await params).id);
  const t = await getTranslations("NewCard");

  return (
    <Screen title={t("title")} back={{ href: `/decks/${deck.id}`, label: deck.name }}>
      <CardForm deckId={deck.id} cardCount={deck.card_count} />
    </Screen>
  );
}
