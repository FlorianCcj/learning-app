import type { Metadata } from "next";
import { getFormatter, getTranslations } from "next-intl/server";
import { getExam } from "@/app/decks/data";
import { Screen } from "@/components/screen";
import { ButtonLink } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { DeleteExam } from "./delete-exam";

export async function generateMetadata({ params }: PageProps<"/exams/[id]">): Promise<Metadata> {
  return { title: (await getExam((await params).id)).name };
}

export default async function ExamPage({ params }: PageProps<"/exams/[id]">) {
  const { id } = await params;
  const [t, nav, review, format, exam] = await Promise.all([
    getTranslations("Exams"),
    getTranslations("Nav"),
    getTranslations("Review"),
    getFormatter(),
    getExam(id),
  ]);
  const { load } = exam;
  const today = load ? load.new_today + load.known_today : 0;

  return (
    <Screen title={exam.name} back={{ href: "/review", label: nav("review") }}>
      <p>
        <span className="text-3xl font-bold">
          {exam.days_left < 0 ? t("passed") : t("daysLeft", { count: exam.days_left })}
        </span>
        <br />
        {format.dateTime(new Date(exam.exam_on), { dateStyle: "full" })}
      </p>
      {load ? (
        <Card className="flex flex-col items-start gap-3">
          <p>{t("seen", { seen: load.seen_count, total: load.card_count })}</p>
          <p>
            {today > 0
              ? t("today", { fresh: load.new_today, known: load.known_today })
              : t("doneToday")}
          </p>
          {today > 0 && (
            <ButtonLink href={`/exams/${id}/review`} icon="review">
              {review("review")}
            </ButtonLink>
          )}
        </Card>
      ) : (
        <p>{t("backToRhythm")}</p>
      )}
      <p className="wrap-anywhere">
        {t("toKnow", { names: format.list([...exam.decks, ...exam.labels]) })}
      </p>
      <DeleteExam examId={id} />
    </Screen>
  );
}
