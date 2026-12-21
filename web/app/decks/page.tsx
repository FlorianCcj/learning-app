import type { Metadata } from "next";
import Link from "next/link";
import { getTranslations } from "next-intl/server";
import { GuestNotices } from "@/components/account/guest-notices";
import { Screen } from "@/components/screen";
import { ButtonLink } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Message } from "@/components/ui/message";
import { Tags } from "@/components/ui/tags";
import { getDecks, getLabels, getMe } from "./data";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Decks"))("title") };
}

export default async function DecksPage({ searchParams }: PageProps<"/decks">) {
  const added = Number((await searchParams).added);
  const t = await getTranslations("Decks");
  const [decks, labels, { guest }, account, access] = await Promise.all([
    getDecks(),
    getLabels(),
    getMe(),
    getTranslations("Account"),
    getTranslations("Access"),
  ]);

  return (
    <Screen title={t("title")}>
      {added > 0 && !guest && <Message>{account("added", { count: added })}</Message>}
      {guest && <GuestNotices guest={guest} hasDecks={decks.length > 0} />}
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
                <span className="text-sm text-muted">
                  {[
                    t("count", { count: deck.card_count }),
                    deck.creator && t("by", { name: deck.creator }),
                    deck.creator && access(`rights.${deck.right}`),
                  ]
                    .filter(Boolean)
                    .join(" · ")}
                </span>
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
