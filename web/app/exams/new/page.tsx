import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getDecks, getLabels } from "@/app/decks/data";
import { Screen } from "@/components/screen";
import { ExamForm } from "./exam-form";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Exams"))("new") };
}

export default async function NewExamPage() {
  const [t, nav, decks, labels] = await Promise.all([
    getTranslations("Exams"),
    getTranslations("Nav"),
    getDecks(),
    getLabels(),
  ]);

  return (
    <Screen title={t("new")} back={{ href: "/review", label: nav("review") }}>
      <p>{t("about")}</p>
      <ExamForm decks={decks} labels={labels} />
    </Screen>
  );
}
