import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getDeck } from "@/app/decks/data";
import { AccessScreen } from "@/components/access/access-screen";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Access"))("title") };
}

export default async function DeckAccessPage({ params }: PageProps<"/decks/[id]/access">) {
  const { id } = await params;
  const deck = await getDeck(id);
  return (
    <AccessScreen
      target={{ kind: "deck", id }}
      page={`/decks/${id}/access`}
      back={{ href: `/decks/${id}`, label: deck.name }}
    />
  );
}
