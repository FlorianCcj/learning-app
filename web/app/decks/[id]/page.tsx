import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Screen } from "@/components/screen";
import { Badge } from "@/components/ui/badge";
import { ButtonLink } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { getCards, getDeck } from "../data";

export async function generateMetadata({ params }: PageProps<"/decks/[id]">): Promise<Metadata> {
  return { title: (await getDeck((await params).id)).name };
}

export default async function DeckPage({ params }: PageProps<"/decks/[id]">) {
  const { id } = await params;
  const [t, deck, cards] = await Promise.all([getTranslations("Deck"), getDeck(id), getCards(id)]);
  const decks = await getTranslations("Decks");

  return (
    <Screen title={deck.name} back={{ href: "/decks", label: decks("title") }}>
      <div className="flex flex-wrap items-center gap-3">
        <span>{decks("count", { count: cards.length })}</span>
        <Badge>{t("private")}</Badge>
      </div>
      <div className="flex flex-wrap gap-3">
        {cards.length > 0 && (
          <ButtonLink href={`/decks/${id}/review`} icon="review">
            {t("review")}
          </ButtonLink>
        )}
        <ButtonLink
          href={`/decks/${id}/cards/new`}
          variant={cards.length > 0 ? "secondary" : "primary"}
        >
          {t("addCards")}
        </ButtonLink>
      </div>
      {/* Le texte s'affiche tel qu'il est écrit ; sa mise en forme arrive avec l'éditeur (lot 5). */}
      <ul className="flex flex-col gap-3 whitespace-pre-wrap wrap-anywhere">
        {cards.map((card) => (
          <li key={card.id}>
            <Card className="flex flex-col gap-2">
              <p className="font-semibold">{card.front}</p>
              <p>{card.back}</p>
            </Card>
          </li>
        ))}
      </ul>
    </Screen>
  );
}
