import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { CardList } from "@/app/decks/[id]/card-list";
import { ReviewChoice } from "@/app/decks/[id]/review-choice";
import { getLabels, getMe, getSharedCards } from "@/app/decks/data";
import { Screen } from "@/components/screen";
import { ButtonLink } from "@/components/ui/button";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("SharedCards"))("title") };
}

/** Le deck virtuel des cartes partagées une à une (D-53). */
export default async function SharedCardsPage() {
  const [t, decks, { cards, creators, labels, in_review }, mine, { kind }] = await Promise.all([
    getTranslations("SharedCards"),
    getTranslations("Decks"),
    getSharedCards(),
    getLabels(),
    getMe(),
  ]);

  return (
    <Screen title={t("title")} back={{ href: "/decks", label: decks("title") }}>
      <p>{t("about")}</p>
      {cards.length === 0 ? (
        <p>{t("none")}</p>
      ) : (
        <>
          <ReviewChoice inReview={in_review} />
          <div>
            <ButtonLink href="/shared-cards/review" icon="review">
              {t("review")}
            </ButtonLink>
          </div>
          <CardList
            cards={cards}
            creators={creators}
            labels={labels}
            mine={mine.map(({ name }) => name)}
            shared
            canEdit={cards.some((card) => card.can_edit)}
            canCopy={kind === "account"}
            canReport={kind === "account"}
          />
        </>
      )}
    </Screen>
  );
}
