import type { Metadata } from "next";
import Link from "next/link";
import { getTranslations } from "next-intl/server";
import { getLabel, getReview } from "@/app/decks/data";
import { Screen } from "@/components/screen";
import { ButtonLink } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { LabelActions } from "./label-actions";

export async function generateMetadata({ params }: PageProps<"/labels/[id]">): Promise<Metadata> {
  return { title: (await getLabel((await params).id)).name };
}

export default async function LabelPage({ params }: PageProps<"/labels/[id]">) {
  const { id } = await params;
  const [t, shared, decks, review, label, { counts }] = await Promise.all([
    getTranslations("Labels"),
    getTranslations("SharedCards"),
    getTranslations("Decks"),
    getTranslations("Review"),
    getLabel(id),
    getReview({ labelId: id }, { mode: "due", size: 1 }),
  ]);
  const empty = label.decks.length + label.cards.length === 0;

  return (
    <Screen title={label.name} back={{ href: "/decks", label: decks("title") }}>
      <p>{t("mineOnly")}</p>
      {empty ? (
        <p>{t("empty")}</p>
      ) : (
        <>
          <p>
            {review("due", { count: counts.due })}
            {", "}
            {review("learnCounts", { fresh: counts.new, fragile: counts.fragile })}
          </p>
          <div>
            <ButtonLink href={`/labels/${id}/review`} icon="review">
              {t("review")}
            </ButtonLink>
          </div>
        </>
      )}
      {label.decks.length > 0 && (
        <section className="flex flex-col gap-3">
          <h2 className="text-xl">{decks("title")}</h2>
          <ul className="flex flex-col gap-3">
            {label.decks.map((deck) => (
              <li key={deck.id}>
                <Card className="flex flex-col gap-1">
                  <Link href={`/decks/${deck.id}`} className="font-semibold underline wrap-anywhere">
                    {deck.name}
                  </Link>
                  <span className="text-sm text-muted">
                    {decks("count", { count: deck.card_count })}
                  </span>
                </Card>
              </li>
            ))}
          </ul>
        </section>
      )}
      {label.cards.length > 0 && (
        <section className="flex flex-col gap-3">
          <h2 className="text-xl">{t("cards")}</h2>
          <ul className="flex flex-col gap-3 wrap-anywhere">
            {label.cards.map((card) => (
              <li key={card.id}>
                <Card className="flex flex-col gap-1">
                  <span className="font-semibold">{card.front}</span>
                  <span className="text-sm text-muted">
                    {card.deck_name ?? shared("title")}
                  </span>
                </Card>
              </li>
            ))}
          </ul>
        </section>
      )}
      <LabelActions labelId={id} name={label.name} />
    </Screen>
  );
}
