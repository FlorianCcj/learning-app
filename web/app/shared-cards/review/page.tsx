import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getReview, readChoice } from "@/app/decks/data";
import { ReviewFlow } from "@/components/review/review-flow";
import { Screen } from "@/components/screen";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Review"))("title") };
}

export default async function SharedCardsReviewPage({
  searchParams,
}: PageProps<"/shared-cards/review">) {
  const { mode, query } = readChoice((await searchParams).mode);
  const [t, shared, review] = await Promise.all([
    getTranslations("Review"),
    getTranslations("SharedCards"),
    getReview({ sharedCards: true }, query),
  ]);

  return (
    <Screen title={t("title")} back={{ href: "/shared-cards", label: shared("title") }}>
      <ReviewFlow key={mode} source={{ sharedCards: true }} review={review} mode={mode} />
    </Screen>
  );
}
