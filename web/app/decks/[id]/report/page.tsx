import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getDeck } from "@/app/decks/data";
import { ReportForm } from "@/components/reports/report-actions";
import { Screen } from "@/components/screen";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Reports"))("report") };
}

/** Un deck public d'un autre ; l'API refuse le reste (D-73). */
export default async function ReportPage({ params }: PageProps<"/decks/[id]/report">) {
  const { id } = await params;
  const [t, deck] = await Promise.all([getTranslations("Reports"), getDeck(id)]);
  return (
    <Screen title={t("report")} back={{ href: `/decks/${id}`, label: deck.name }}>
      <ReportForm deckId={id} />
    </Screen>
  );
}
