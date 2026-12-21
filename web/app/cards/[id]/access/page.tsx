import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getCard } from "@/app/decks/data";
import { AccessScreen } from "@/components/access/access-screen";
import { Card } from "@/components/ui/card";
import { Markdown } from "@/components/ui/markdown";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Access"))("title") };
}

/** Une carte se partage seule, sans montrer le reste de son deck (CA-19). */
export default async function CardAccessPage({ params }: PageProps<"/cards/[id]/access">) {
  const { id } = await params;
  const [shared, card] = await Promise.all([getTranslations("SharedCards"), getCard(id)]);
  return (
    <AccessScreen
      target={{ kind: "card", id }}
      page={`/cards/${id}/access`}
      back={
        card.deck_name === null
          ? { href: "/shared-cards", label: shared("title") }
          : { href: `/decks/${card.deck_id}`, label: card.deck_name }
      }
    >
      <Card className="font-semibold wrap-anywhere">
        <Markdown>{card.front}</Markdown>
      </Card>
    </AccessScreen>
  );
}
