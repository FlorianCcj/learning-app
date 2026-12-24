import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getLabel, getReview, readChoice } from "@/app/decks/data";
import { Review } from "@/components/review/review";
import { Screen } from "@/components/screen";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Review"))("title") };
}

export default async function LabelReviewPage({
  params,
  searchParams,
}: PageProps<"/labels/[id]/review">) {
  const { id } = await params;
  const { mode, query } = readChoice((await searchParams).mode);
  const [t, label, review] = await Promise.all([
    getTranslations("Review"),
    getLabel(id),
    getReview({ labelId: id }, query),
  ]);

  return (
    <Screen title={t("title")} back={{ href: `/labels/${id}`, label: label.name }}>
      <Review source={{ labelId: id }} review={review} mode={mode} />
    </Screen>
  );
}
