import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getReview, readChoice } from "@/app/decks/data";
import { Review } from "@/components/review/review";
import { Screen } from "@/components/screen";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Review"))("title") };
}

/** Tous mes decks d'un coup. */
export default async function ReviewPage({ searchParams }: PageProps<"/review/session">) {
  const { mode, query } = readChoice((await searchParams).mode);
  const [t, nav, review] = await Promise.all([
    getTranslations("Review"),
    getTranslations("Nav"),
    getReview({}, query),
  ]);

  return (
    <Screen title={t("title")} back={{ href: "/review", label: nav("review") }}>
      <Review source={{}} review={review} mode={mode} />
    </Screen>
  );
}
