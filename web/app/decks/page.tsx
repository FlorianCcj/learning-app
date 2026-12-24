import type { Metadata } from "next";
import Link from "next/link";
import { getTranslations } from "next-intl/server";
import { GuestNotices } from "@/components/account/guest-notices";
import { folderName } from "@/components/labels/folder-name";
import { Icon } from "@/components/ui/icon";
import { Screen } from "@/components/screen";
import { Badge } from "@/components/ui/badge";
import { ButtonLink } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Message } from "@/components/ui/message";
import { Tags } from "@/components/ui/tags";
import type { components } from "@/lib/api/schema";
import { getDecks, getFolders, getLabels, getMe, getSharedCards } from "./data";

type Deck = components["schemas"]["DeckAnswer"];
const FILTERS = ["all", "mine", "shared"] as const;
const LISTED: Record<(typeof FILTERS)[number], (decks: Deck[]) => Deck[]> = {
  all: (decks) => decks,
  mine: (decks) => decks.filter((deck) => deck.creator === null),
  shared: (decks) => decks.filter((deck) => deck.creator !== null),
};

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Decks"))("title") };
}

export default async function DecksPage({ searchParams }: PageProps<"/decks">) {
  const { added: addedText, show } = await searchParams;
  const added = Number(addedText);
  const shown = FILTERS.find((filter) => filter === show) ?? "all";
  const t = await getTranslations("Decks");
  const [
    decks,
    labels,
    { guest },
    account,
    access,
    alone,
    sharedCards,
    trash,
    folders,
    folderTexts,
  ] = await Promise.all([
    getDecks(),
    getLabels(),
    getMe(),
    getTranslations("Account"),
    getTranslations("Access"),
    getSharedCards(),
    getTranslations("SharedCards"),
    getTranslations("Trash"),
    getFolders(),
    getTranslations("Folders"),
  ]);
  const mine = LISTED.mine(decks);

  return (
    <Screen title={t("title")}>
      {added > 0 && !guest && <Message>{account("added", { count: added })}</Message>}
      {guest && <GuestNotices guest={guest} hasDecks={decks.length > 0} />}
      {mine.length > 0 && mine.length < decks.length && (
        <nav aria-label={t("show")} className="flex flex-wrap gap-3">
          {FILTERS.map((filter) => (
            <ButtonLink
              key={filter}
              href={filter === "all" ? "/decks" : `/decks?show=${filter}`}
              variant={filter === shown ? "secondary" : "ghost"}
              aria-current={filter === shown ? "page" : undefined}
            >
              {t(`filters.${filter}`)}
            </ButtonLink>
          ))}
        </nav>
      )}
      {alone.cards.length > 0 && shown !== "mine" && (
        <Card className="flex flex-col gap-1">
          <Link href="/shared-cards" className="font-semibold underline">
            {sharedCards("title")}
          </Link>
          <span className="text-sm text-muted">
            {t("count", { count: alone.cards.length })}
          </span>
        </Card>
      )}
      {decks.length === 0 ? (
        alone.cards.length === 0 && <p>{t("none")}</p>
      ) : (
        <ul className="flex flex-col gap-3">
          {LISTED[shown](decks).map((deck) => (
            <li key={deck.id}>
              <Card className="flex flex-col items-start gap-1">
                <Link
                  href={`/decks/${deck.id}`}
                  className="font-semibold underline wrap-anywhere"
                >
                  {deck.name}
                </Link>
                {deck.erased_in_days !== null && <Badge>{trash("deleted")}</Badge>}
                <span className="text-sm text-muted">
                  {[
                    deck.erased_in_days !== null &&
                      trash("left", { days: deck.erased_in_days }),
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
        <ButtonLink href="/decks/trash" variant="ghost">
          {trash("title")}
        </ButtonLink>
      </div>
      {folders.length > 0 && (
        <section className="flex flex-col gap-3">
          <h2 className="text-xl">{folderTexts("title")}</h2>
          <ul className="flex flex-col gap-3">
            {folders.map((folder) => (
              <li key={folder.id}>
                <Card className="flex flex-col gap-1">
                  <Link
                    href={`/labels/${folder.id}`}
                    className="inline-flex items-center gap-2 font-semibold underline wrap-anywhere"
                  >
                    <Icon name="folder" />
                    {folderName(folderTexts, folder)}
                  </Link>
                  <span className="text-sm text-muted">
                    {[
                      folderTexts("items", { count: folder.item_count }),
                      access(`rights.${folder.right}`),
                    ].join(" · ")}
                  </span>
                </Card>
              </li>
            ))}
          </ul>
        </section>
      )}
      {labels.length > 0 && (
        <section className="flex flex-col gap-3">
          <h2 className="text-xl">{t("labels")}</h2>
          <Tags tags={labels.map(({ id, name }) => ({ name, href: `/labels/${id}` }))} />
        </section>
      )}
    </Screen>
  );
}
