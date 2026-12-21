import type { Metadata } from "next";
import Link from "next/link";
import { getTranslations } from "next-intl/server";
import { getOverview } from "@/app/decks/data";
import { Screen } from "@/components/screen";
import { ButtonLink } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Nav"))("review") };
}

/** Comment je révise : la révision du jour d'abord, puis apprendre, puis deck par deck (D-99). */
export default async function ReviewHome() {
  const [t, nav, deckTexts, home] = await Promise.all([
    getTranslations("Review"),
    getTranslations("Nav"),
    getTranslations("Decks"),
    getTranslations("Home"),
  ]);
  const { decks } = await getOverview();
  const total = (of: "due" | "new" | "fragile") =>
    decks.reduce((sum, deck) => sum + deck.counts[of], 0);
  const [due, fresh, fragile] = [total("due"), total("new"), total("fragile")];

  if (decks.length === 0) {
    return (
      <Screen title={nav("review")}>
        <p>{deckTexts("none")}</p>
        <div>
          <ButtonLink href="/decks/new">{home("create")}</ButtonLink>
        </div>
      </Screen>
    );
  }

  return (
    <Screen title={nav("review")}>
      <Card className="flex flex-col items-start gap-3">
        <h2 className="text-xl">{t("today")}</h2>
        <p>{due > 0 ? t("due", { count: due }) : t("nothing")}</p>
        {due > 0 && (
          <ButtonLink href="/review/session" icon="review">
            {t("review")}
          </ButtonLink>
        )}
      </Card>
      {fresh + fragile > 0 && (
        <Card className="flex flex-col items-start gap-3">
          <h2 className="text-xl">{t("learn")}</h2>
          <p>{t("learnCounts", { fresh, fragile })}</p>
          <ButtonLink
            href="/review/session?mode=learn"
            variant={due > 0 ? "secondary" : "primary"}
          >
            {t("learn")}
          </ButtonLink>
        </Card>
      )}
      <section className="flex flex-col gap-3">
        <h2 className="text-xl">{t("byDeck")}</h2>
        <ul className="flex flex-col gap-3">
          {decks.map((deck) => (
            <li key={deck.id}>
              <Card className="flex flex-col gap-1">
                <Link
                  href={`/decks/${deck.id}/review`}
                  className="font-semibold underline wrap-anywhere"
                >
                  {deck.name}
                </Link>
                <span className="text-sm text-muted">
                  {[
                    t("due", { count: deck.counts.due }),
                    deckTexts("count", { count: deck.card_count }),
                  ].join(" · ")}
                </span>
              </Card>
            </li>
          ))}
        </ul>
      </section>
    </Screen>
  );
}
