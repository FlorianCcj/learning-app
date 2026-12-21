import type { Metadata } from "next";
import Link from "next/link";
import { getTranslations } from "next-intl/server";
import { Screen } from "@/components/screen";
import { ButtonLink } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Tags } from "@/components/ui/tags";
import { getDecks, getLabels } from "./data";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Decks"))("title") };
}

export default async function DecksPage() {
  const t = await getTranslations("Decks");
  const [decks, labels] = await Promise.all([getDecks(), getLabels()]);

  return (
    <Screen title={t("title")}>
      {decks.length === 0 ? (
        <p>{t("none")}</p>
      ) : (
        <ul className="flex flex-col gap-3">
          {decks.map((deck) => (
            <li key={deck.id}>
              <Card className="flex flex-col gap-1">
                <Link href={`/decks/${deck.id}`} className="font-semibold underline wrap-anywhere">
                  {deck.name}
                </Link>
                <span className="text-sm text-muted">{t("count", { count: deck.card_count })}</span>
              </Card>
            </li>
          ))}
        </ul>
      )}
      <div className="flex flex-wrap gap-3">
        <ButtonLink href="/decks/new">{t("new")}</ButtonLink>
        <ButtonLink href="/import" variant="secondary">
          {t("import")}
        </ButtonLink>
      </div>
      {labels.length > 0 && (
        <section className="flex flex-col gap-3">
          <h2 className="text-xl">{t("labels")}</h2>
          <Tags tags={labels.map(({ id, name }) => ({ name, href: `/labels/${id}` }))} />
        </section>
      )}
    </Screen>
  );
}
