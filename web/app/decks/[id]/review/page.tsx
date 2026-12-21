import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { ReviewFlow } from "@/components/review/review-flow";
import { Screen } from "@/components/screen";
import { getDeck, getReview, readChoice } from "../../data";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Review"))("title") };
}

export default async function DeckReviewPage({
  params,
  searchParams,
}: PageProps<"/decks/[id]/review">) {
  const { id } = await params;
  const { mode, query } = readChoice((await searchParams).mode);
  const [t, deck, review] = await Promise.all([
    getTranslations("Review"),
    getDeck(id),
    getReview({ deckId: id }, query),
  ]);

  return (
    <Screen title={t("title")} back={{ href: `/decks/${id}`, label: deck.name }}>
      <ReviewFlow key={mode} source={{ deckId: id }} review={review} mode={mode} />
    </Screen>
  );
}
