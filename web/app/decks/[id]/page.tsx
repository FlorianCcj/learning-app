import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Screen } from "@/components/screen";
import { Badge } from "@/components/ui/badge";
import { ButtonLink } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { LabelEditor } from "@/components/labels/label-editor";
import { Markdown } from "@/components/ui/markdown";
import { Tags } from "@/components/ui/tags";
import { getCards, getDeck, getDeckLabels, getLabels, getReview } from "../data";
import { CardActions } from "./card-actions";
import { DeckActions } from "./deck-actions";

export async function generateMetadata({ params }: PageProps<"/decks/[id]">): Promise<Metadata> {
  return { title: (await getDeck((await params).id)).name };
}

export default async function DeckPage({ params }: PageProps<"/decks/[id]">) {
  const { id } = await params;
  const [t, decks, editor, deck, cards, allLabels, labels, { counts }] = await Promise.all([
    getTranslations("Deck"),
    getTranslations("Decks"),
    getTranslations("CardEditor"),
    getDeck(id),
    getCards(id),
    getLabels(),
    getDeckLabels(id),
    getReview({ deckId: id }, { mode: "due", size: 1 }),
  ]);

  const mine = allLabels.map(({ name }) => name);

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
      <Tags tags={labels.deck.map(({ id, name }) => ({ name, href: `/labels/${id}` }))} />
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
        <LabelEditor
          target={{ deckId: id }}
          current={labels.deck.map(({ name }) => name)}
          mine={mine}
        />
      </div>
      <ul className="flex flex-col gap-3 wrap-anywhere">
        {cards.map((card) => (
          <li key={card.id}>
            <Card className="flex flex-col gap-2">
              {card.suspended && (
                <div>
                  <Badge>{t("suspended")}</Badge>
                </div>
              )}
              {card.kind !== "one_way" && (
                <div>
                  <Badge>{editor(`kinds.${card.kind}`)}</Badge>
                </div>
              )}
              <div className="font-semibold">
                <Markdown>{card.front}</Markdown>
              </div>
              {card.back && <Markdown>{card.back}</Markdown>}
              <Tags tags={(labels.cards[card.id] ?? []).map((name) => ({ name }))} />
              <CardActions
                cardId={card.id}
                suspended={card.suspended}
                started={card.started}
                labels={labels.cards[card.id] ?? []}
                mine={mine}
              />
            </Card>
          </li>
        ))}
      </ul>
      <DeckActions deckId={id} cardCount={cards.length} />
    </Screen>
  );
}
