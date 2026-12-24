import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getMyReports } from "@/app/decks/data";
import { CommentForm } from "@/components/reports/report-actions";
import { ReportCard } from "@/components/reports/report-card";
import { Screen } from "@/components/screen";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Reports"))("title") };
}

/** Ce que j'ai signalé, même après la décision ; j'y ajoute un commentaire (CA-51). */
export default async function MyReportsPage() {
  const [t, nav, reports] = await Promise.all([
    getTranslations("Reports"),
    getTranslations("Nav"),
    getMyReports(),
  ]);
  return (
    <Screen title={t("title")} back={{ href: "/me", label: nav("me") }}>
      {reports.length === 0 && <p>{t("none")}</p>}
      <ul className="flex flex-col gap-4">
        {reports.map((report) => (
          <li key={report.id}>
            <ReportCard report={report}>
              <CommentForm reportId={report.id} />
            </ReportCard>
          </li>
        ))}
      </ul>
    </Screen>
  );
}
