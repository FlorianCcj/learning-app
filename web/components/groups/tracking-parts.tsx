import { getLocale, getTranslations } from "next-intl/server";
import type { components } from "@/lib/api/schema";

type Progress = components["schemas"]["ProgressAnswer"];
type Line = components["schemas"]["StudentLineAnswer"];

/** Cartes nouvelles, fragiles et acquises : jamais une note (D-102, CA-79). */
export async function ProgressText({ progress }: { progress: Progress }) {
  const t = await getTranslations("Tracking");
  const known = progress.cards ? Math.round((progress.known * 100) / progress.cards) : 0;
  return (
    <span className="text-sm">
      {t("progress", {
        new: progress.new,
        fragile: progress.fragile,
        known: progress.known,
        percent: known,
      })}
    </span>
  );
}

/** La ligne d'un élève, telle que l'enseignant la voit ; l'élève voit la sienne (D-108). */
export async function StudentLine({ line }: { line: Line }) {
  const [t, locale] = await Promise.all([getTranslations("Tracking"), getLocale()]);
  const date = new Intl.DateTimeFormat(locale, { dateStyle: "medium" });
  if (!line.sharing || !line.progress) return <p className="text-sm">{t("notSharing")}</p>;
  return (
    <div className="flex flex-col gap-2">
      <ProgressText progress={line.progress} />
      <span className="text-sm text-muted">
        {line.last_review
          ? t("lastReview", { date: date.format(new Date(line.last_review)) })
          : t("neverReviewed")}
      </span>
      <ul className="flex flex-col gap-1">
        {line.decks.map((deck) => (
          <li key={deck.deck_id} className="flex flex-wrap gap-2 text-sm wrap-anywhere">
            <span className="font-semibold">{deck.name}</span>
            <span className="text-muted">{deck.added ? t("added") : t("notAdded")}</span>
            <ProgressText progress={deck.progress} />
          </li>
        ))}
      </ul>
    </div>
  );
}
