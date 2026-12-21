import type { Metadata } from "next";
import { getLocale, getTranslations } from "next-intl/server";
import { getStudentWeeks } from "@/app/decks/data";
import { ProgressText } from "@/components/groups/tracking-parts";
import { Screen } from "@/components/screen";
import { Card } from "@/components/ui/card";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Tracking"))("weeks") };
}

/** Semaine par semaine, depuis l'entrée dans le groupe : rien d'avant, aucune note (CA-103). */
export default async function StudentWeeks({
  params,
}: PageProps<"/groups/[id]/tracking/[member]">) {
  const { id, member } = await params;
  const [t, locale, weeks] = await Promise.all([
    getTranslations("Tracking"),
    getLocale(),
    getStudentWeeks(id, member),
  ]);
  const date = new Intl.DateTimeFormat(locale, { dateStyle: "medium" });
  return (
    <Screen title={t("weeks")} back={{ href: `/groups/${id}/tracking`, label: t("title") }}>
      <p>{t("weeksAbout")}</p>
      <ol className="flex flex-col gap-3">
        {weeks.map((week) => (
          <li key={week.at}>
            <Card className="flex flex-col gap-1">
              <span className="font-semibold">{date.format(new Date(week.at))}</span>
              <ProgressText progress={week.progress} />
            </Card>
          </li>
        ))}
      </ol>
    </Screen>
  );
}
