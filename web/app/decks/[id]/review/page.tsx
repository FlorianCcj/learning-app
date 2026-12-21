import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Screen } from "@/components/screen";
import { getDeck, getReview } from "../../data";
import { ReviewSession } from "./review-session";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Review"))("title") };
}

export default async function ReviewPage({ params }: PageProps<"/decks/[id]/review">) {
  const { id } = await params;
  const [t, deck, review] = await Promise.all([
    getTranslations("Review"),
    getDeck(id),
    getReview(id),
  ]);

  return (
    <Screen title={t("title")} back={{ href: `/decks/${id}`, label: deck.name }}>
      <ReviewSession deckId={id} review={review} />
    </Screen>
  );
}
