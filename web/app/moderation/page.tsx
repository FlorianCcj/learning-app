import type { Metadata } from "next";
import Link from "next/link";
import { getFormatter, getTranslations } from "next-intl/server";
import { getModeration } from "@/app/decks/data";
import {
  AllowRepublish,
  CommentForm,
  RemoveForm,
  StateButtons,
} from "@/components/reports/report-actions";
import { ReportCard } from "@/components/reports/report-card";
import { Screen } from "@/components/screen";
import { Card } from "@/components/ui/card";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Moderation"))("title") };
}

/** Pour les administrateurs de l'instance seulement ; l'API refuse les autres (CA-98). */
export default async function ModerationPage() {
  const [t, nav, format, { reports, removals }] = await Promise.all([
    getTranslations("Moderation"),
    getTranslations("Nav"),
    getFormatter(),
    getModeration(),
  ]);
  return (
    <Screen title={t("title")} back={{ href: "/me", label: nav("me") }}>
      <section className="flex flex-col gap-4">
        <h2 className="text-xl">{t("reports", { count: reports.length })}</h2>
        <ul className="flex flex-col gap-4">
          {reports.map((report) => (
            <li key={report.id}>
              <ReportCard report={report}>
                <StateButtons reportId={report.id} state={report.state} />
                {report.deck_id && <RemoveForm deckId={report.deck_id} />}
                <CommentForm reportId={report.id} admin />
              </ReportCard>
            </li>
          ))}
        </ul>
      </section>
      <section className="flex flex-col gap-4">
        <h2 className="text-xl">{t("removals", { count: removals.length })}</h2>
        <ul className="flex flex-col gap-4">
          {removals.map((removal) => (
            <li key={removal.deck_id}>
              <Card className="flex flex-col gap-2 wrap-anywhere">
                <Link href={`/decks/${removal.deck_id}`} className="font-semibold underline">
                  {removal.deck_name}
                </Link>
                <span className="text-sm text-muted">
                  {format.dateTime(new Date(removal.removed_at), { dateStyle: "medium" })}
                </span>
                <p>{t("reasonWas", { reason: removal.reason })}</p>
                {removal.contest && <p>{t("contestWas", { text: removal.contest })}</p>}
                {removal.republish_allowed ? (
                  <p>{t("allowed")}</p>
                ) : (
                  <AllowRepublish deckId={removal.deck_id} />
                )}
              </Card>
            </li>
          ))}
        </ul>
      </section>
    </Screen>
  );
}
