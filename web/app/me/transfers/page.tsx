import type { Metadata } from "next";
import { getLocale, getTranslations } from "next-intl/server";
import { getMyTransfers } from "@/app/decks/data";
import { Screen } from "@/components/screen";
import { Card } from "@/components/ui/card";
import { OfferActions } from "./offer-actions";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Transfer"))("offers") };
}

/** Le rôle de créateur qu'on me propose : ce qu'il engage et la date limite (D-67). */
export default async function TransfersPage() {
  const [t, nav, locale, offers] = await Promise.all([
    getTranslations("Transfer"),
    getTranslations("Nav"),
    getLocale(),
    getMyTransfers(),
  ]);
  const date = new Intl.DateTimeFormat(locale, { dateStyle: "long" });
  return (
    <Screen title={t("offers")} back={{ href: "/me", label: nav("me") }}>
      <p>{t("commitment")}</p>
      {offers.length === 0 && <p>{t("none")}</p>}
      <ul className="flex flex-col gap-4">
        {offers.map((offer) => (
          <li key={offer.id}>
            <Card className="flex flex-col gap-3 wrap-anywhere">
              <span className="font-semibold">
                {t(`kinds.${offer.kind}`, { name: offer.name })}
              </span>
              <span className="text-sm text-muted">
                {[
                  offer.creator && t("from", { name: `@${offer.creator}` }),
                  t("until", { date: date.format(new Date(offer.answer_by)) }),
                ]
                  .filter(Boolean)
                  .join(" · ")}
              </span>
              <OfferActions id={offer.id} />
            </Card>
          </li>
        ))}
      </ul>
    </Screen>
  );
}
