import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getExam, getReview } from "@/app/decks/data";
import { ReviewFlow } from "@/components/review/review-flow";
import { Screen } from "@/components/screen";
import { SIZES } from "@/lib/review/types";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Review"))("title") };
}

export default async function ExamReviewPage({ params }: PageProps<"/exams/[id]/review">) {
  const { id } = await params;
  const [t, exam, review] = await Promise.all([
    getTranslations("Review"),
    getExam(id),
    getReview({ examId: id }, { mode: "due", size: SIZES[0] }),
  ]);

  return (
    <Screen title={t("title")} back={{ href: `/exams/${id}`, label: exam.name }}>
      <ReviewFlow source={{ examId: id }} review={review} mode="due" />
    </Screen>
  );
}
