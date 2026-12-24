import type { Metadata } from "next";
import Link from "next/link";
import { getTranslations } from "next-intl/server";
import { getGroup, getTracking } from "@/app/decks/data";
import { ProgressText, StudentLine } from "@/components/groups/tracking-parts";
import { Screen } from "@/components/screen";
import { Card } from "@/components/ui/card";
import { TrackingFilters } from "./tracking-filters";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Tracking"))("title") };
}

const one = (value: string | string[] | undefined) => (Array.isArray(value) ? value[0] : value);

/** Le suivi de la classe : à un propriétaire qui a déclaré y enseigner, jamais à un modérateur
 * (CA-76). Les filtres se combinent et l'ensemble ne porte que sur les élèves montrés (CA-78). */
export default async function TrackingPage({
  params,
  searchParams,
}: PageProps<"/groups/[id]/tracking">) {
  const [{ id }, query] = await Promise.all([params, searchParams]);
  const filters = {
    text: one(query.text) ?? "",
    deck_id: one(query.deck) || undefined,
    added: one(query.added) === "yes" ? true : one(query.added) === "no" ? false : undefined,
    known_below: one(query.below) ? Number(one(query.below)) : undefined,
  };
  const [t, group, tracking] = await Promise.all([
    getTranslations("Tracking"),
    getGroup(id),
    getTracking(id, filters),
  ]);
  const shown = tracking.students.length;

  return (
    <Screen title={t("title")} back={{ href: `/groups/${id}`, label: group.name }}>
      <p>{t("about")}</p>
      <TrackingFilters
        decks={tracking.decks}
        values={{
          text: filters.text,
          deck: filters.deck_id ?? "",
          added: one(query.added) ?? "",
          below: one(query.below) ?? "",
        }}
      />
      <Card className="flex flex-col gap-1" aria-live="polite">
        <p className="font-semibold">{t("shown", { count: shown })}</p>
        <ProgressText progress={tracking.progress} />
        {tracking.not_sharing > 0 && (
          <span className="text-sm text-muted">
            {t("notSharingCount", { count: tracking.not_sharing })}
          </span>
        )}
      </Card>
      <ul className="flex flex-col gap-3">
        {tracking.students.map((line) => (
          <li key={line.membership_id}>
            <Card className="flex flex-col gap-2">
              <div className="flex flex-wrap items-baseline gap-2 wrap-anywhere">
                <span className="font-semibold">{`@${line.pseudonym}`}</span>
                {line.name && <span className="text-sm">{line.name}</span>}
              </div>
              <StudentLine line={line} />
              {line.sharing && (
                <Link
                  href={`/groups/${id}/tracking/${line.membership_id}`}
                  className="text-sm underline"
                >
                  {t("weeksOf", { name: `@${line.pseudonym}` })}
                </Link>
              )}
            </Card>
          </li>
        ))}
      </ul>
    </Screen>
  );
}
