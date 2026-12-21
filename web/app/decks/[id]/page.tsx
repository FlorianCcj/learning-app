import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Screen } from "@/components/screen";
import { Badge } from "@/components/ui/badge";
import { ButtonLink } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { getCards, getDeck, getReview } from "../data";
import { CardActions } from "./card-actions";

export async function generateMetadata({ params }: PageProps<"/decks/[id]">): Promise<Metadata> {
  return { title: (await getDeck((await params).id)).name };
}

export default async function DeckPage({ params }: PageProps<"/decks/[id]">) {
  const { id } = await params;
  const [t, decks, deck, cards, { counts }] = await Promise.all([
    getTranslations("Deck"),
    getTranslations("Decks"),
    getDeck(id),
    getCards(id),
    getReview(id, { mode: "due", size: 1 }),
  ]);

  return (
    <Screen title={deck.name} back={{ href: "/decks", label: decks("title") }}>
      <div className="flex flex-wrap items-center gap-3">
        <span>{decks("count", { count: cards.length })}</span>
        <Badge>{t("private")}</Badge>
      </div>
      {cards.length > 0 && (
        <p>
          {t("progress", { fresh: counts.new, fragile: counts.fragile, known: counts.known })}
          {counts.suspended > 0 && `, ${t("suspendedCount", { count: counts.suspended })}`}
        </p>
      )}
      <div className="flex flex-wrap gap-3">
        {cards.length > 0 && (
          <>
            <ButtonLink href={`/decks/${id}/review`} icon="review">
              {t("review")}
            </ButtonLink>
            <ButtonLink href={`/decks/${id}/review?mode=cram`} variant="secondary">
              {t("cram")}
            </ButtonLink>
          </>
        )}
        <ButtonLink
          href={`/decks/${id}/cards/new`}
          variant={cards.length > 0 ? "secondary" : "primary"}
        >
          {t("addCards")}
        </ButtonLink>
        <ButtonLink href={`/import?deck=${id}`} variant="secondary">
          {t("importCards")}
        </ButtonLink>
      </div>
      {/* Le texte s'affiche tel qu'il est écrit ; sa mise en forme arrive avec l'éditeur (lot 5). */}
      <ul className="flex flex-col gap-3 wrap-anywhere">
        {cards.map((card) => (
          <li key={card.id}>
            <Card className="flex flex-col gap-2">
              {card.suspended && (
                <div>
                  <Badge>{t("suspended")}</Badge>
                </div>
              )}
              <p className="font-semibold whitespace-pre-wrap">{card.front}</p>
              <p className="whitespace-pre-wrap">{card.back}</p>
              <CardActions cardId={card.id} suspended={card.suspended} started={card.started} />
            </Card>
          </li>
        ))}
      </ul>
    </Screen>
  );
}
