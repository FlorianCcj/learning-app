import { getFormatter, getTranslations } from "next-intl/server";
import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import type { components } from "@/lib/api/schema";

type Report = components["schemas"]["SentReportAnswer"];

/** Ce qui a été envoyé, son état, la décision et les échanges. `children` : les actions.
 * `reporter` n'est donné qu'à la modération : sans lui, la personne lit son propre signalement. */
export async function ReportCard({
  report,
  children,
}: {
  report: Report;
  children?: React.ReactNode;
}) {
  const [t, format] = await Promise.all([getTranslations("Reports"), getFormatter()]);
  return (
    <Card className="flex flex-col gap-3 wrap-anywhere">
      <div className="flex flex-wrap items-center gap-2">
        {report.deck_id ? (
          <Link href={`/decks/${report.deck_id}`} className="font-semibold underline">
            {report.deck_name}
          </Link>
        ) : (
          <span className="font-semibold">{report.deck_name}</span>
        )}
        <Badge>{t(`states.${report.state}`)}</Badge>
        {report.decision && <Badge>{t(`decisions.${report.decision}`)}</Badge>}
      </div>
      <span className="text-sm text-muted">
        {[
          t(`categories.${report.category}`),
          format.dateTime(new Date(report.created_at), { dateStyle: "medium" }),
          report.reporter && `@${report.reporter}`,
        ]
          .filter(Boolean)
          .join(" · ")}
      </span>
      <p className="whitespace-pre-line">{report.text}</p>
      {report.comments.length > 0 && (
        <ul className="flex flex-col gap-2 border-l-2 border-line pl-3">
          {report.comments.map((comment, index) => (
            <li key={index} className="flex flex-col">
              <span className="text-sm text-muted">
                {comment.by_admin
                  ? t("fromAdmin")
                  : report.reporter
                    ? `@${report.reporter}`
                    : t("fromReporter")}
              </span>
              <span className="whitespace-pre-line">{comment.text}</span>
            </li>
          ))}
        </ul>
      )}
      {children}
    </Card>
  );
}
