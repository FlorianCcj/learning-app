import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import type { RightName } from "@/components/access/types";
import { Screen } from "@/components/screen";
import { Badge } from "@/components/ui/badge";
import { ButtonDownload, ButtonLink } from "@/components/ui/button";
import { folderName } from "@/components/labels/folder-name";
import { LabelEditor } from "@/components/labels/label-editor";
import { PutInFolder } from "@/components/labels/put-in-folder";
import { Message } from "@/components/ui/message";
import { Tags } from "@/components/ui/tags";
import {
  getCards,
  getDeck,
  getDeckLabels,
  getDecks,
  getLabels,
  getMe,
  getPublication,
  getRemoval,
  getReview,
} from "../data";
import { CancelDeletion } from "../cancel-deletion";
import { ContestForm } from "@/components/reports/report-actions";
import { CardList } from "./card-list";
import { CopyDeck } from "./copy-deck";
import { DeckActions } from "./deck-actions";
import { ReviewChoice } from "./review-choice";

/** Les droits qui permettent de partager (D-39). L'API refuse les autres. */
const MANAGERS: RightName[] = ["manage", "own", "create"];

export async function generateMetadata({
  params,
}: PageProps<"/decks/[id]">): Promise<Metadata> {
  return { title: (await getDeck((await params).id)).name };
}

export default async function DeckPage({ params }: PageProps<"/decks/[id]">) {
  const { id } = await params;
  const [
    t,
    access,
    decks,
    allDecks,
    deck,
    cards,
    allLabels,
    labels,
    { counts },
    { kind },
    copy,
    trash,
    folderTexts,
  ] = await Promise.all([
    getTranslations("Deck"),
    getTranslations("Access"),
    getTranslations("Decks"),
    getDecks(),
    getDeck(id),
    getCards(id),
    getLabels(),
    getDeckLabels(id),
    getReview({ deckId: id }, { mode: "due", size: 1 }),
    getMe(),
    getTranslations("Copy"),
    getTranslations("Trash"),
    getTranslations("Folders"),
  ]);
  const manager = kind === "account" && MANAGERS.includes(deck.right);
  const [publication, removal, publish, reports] = await Promise.all([
    kind === "account" ? getPublication(id) : null,
    manager ? getRemoval(id) : null,
    getTranslations("Publish"),
    getTranslations("Reports"),
  ]);
  const exportTexts = await getTranslations("Export");

  const mine = allLabels.map(({ name }) => name);

  return (
    <Screen
      title={deck.kept ? trash("kept", { name: deck.name }) : deck.name}
      back={{ href: "/decks", label: decks("title") }}
    >
      <div className="flex flex-wrap items-center gap-3">
        <span>{decks("count", { count: cards.length })}</span>
        <Badge>
          {deck.creator
            ? access(`rights.${deck.right}`)
            : deck.shared
              ? t("shared")
              : t("private")}
        </Badge>
        {deck.creator && <span>{t("by", { name: deck.creator })}</span>}
        {publication?.public && <Badge icon="catalog">{publish("public")}</Badge>}
      </div>
      {removal && (
        <Message kind="warning">
          {[
            reports("removed", { reason: removal.reason }),
            removal.republish_allowed
              ? reports("republishAllowed")
              : reports("republishNeedsAdmin"),
          ].join(" ")}
        </Message>
      )}
      {removal && !deck.creator && !removal.contested_at && <ContestForm deckId={id} />}
      {removal?.contested_at && <p>{reports("contested")}</p>}
      {publication && publication.public_tags.length > 0 && (
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-sm text-muted">{publish("publicTags")}</span>
          {publication.public_tags.map((tag) => (
            <Badge key={tag}>{tag}</Badge>
          ))}
        </div>
      )}
      {deck.erased_in_days !== null && (
        <Message kind="warning">
          {[
            !deck.kept &&
              (deck.creator
                ? trash("deletedBy", { name: `@${deck.creator}` })
                : trash("deletedByMe")),
            deck.kept && trash("aboutKept"),
            `${trash("left", { days: deck.erased_in_days })}.`,
            (deck.kept || deck.creator) && trash("toKeep"),
          ]
            .filter(Boolean)
            .join(" ")}
        </Message>
      )}
      {deck.copied_from && (
        <p className="text-sm text-muted">{copy("from", { name: deck.copied_from })}</p>
      )}
      {deck.creator && <ReviewChoice deckId={id} inReview={deck.in_review} />}
      {cards.length > 0 && (
        <p>
          {t("progress", { fresh: counts.new, fragile: counts.fragile, known: counts.known })}
          {counts.suspended > 0 && `, ${t("suspendedCount", { count: counts.suspended })}`}
        </p>
      )}
      <Tags
        tags={[
          ...labels.folders.map((folder) => ({
            name: folderName(folderTexts, folder),
            href: `/labels/${folder.id}`,
            icon: "folder" as const,
          })),
          ...labels.deck.map(({ id, name }) => ({ name, href: `/labels/${id}` })),
        ]}
      />
      <div className="flex flex-wrap gap-3">
        {cards.length > 0 && (
          <>
            <ButtonLink href={`/decks/${id}/review`} icon="review">
              {t("review")}
            </ButtonLink>
            <ButtonLink href={`/decks/${id}/review?mode=cram`} variant="secondary">
              {t("cram")}
            </ButtonLink>
          </>
        )}
        {deck.right !== "read" && (
          <>
            <ButtonLink
              href={`/decks/${id}/cards/new`}
              variant={cards.length > 0 ? "secondary" : "primary"}
            >
              {t("addCards")}
            </ButtonLink>
            <ButtonLink href={`/import?deck=${id}`} variant="secondary">
              {t("importCards")}
            </ButtonLink>
          </>
        )}
        {MANAGERS.includes(deck.right) && (
          <ButtonLink href={`/decks/${id}/access`} variant="secondary">
            {t("share")}
          </ButtonLink>
        )}
        {kind === "account" &&
          MANAGERS.includes(deck.right) &&
          deck.erased_in_days === null && (
            <ButtonLink href={`/decks/${id}/publish`} variant="secondary" icon="catalog">
              {publication?.public ? publish("title") : publish("publish")}
            </ButtonLink>
          )}
        <LabelEditor
          target={{ deckId: id }}
          current={labels.deck.map(({ name }) => name)}
          mine={mine}
        />
        {kind === "account" && MANAGERS.includes(deck.right) && (
          <PutInFolder
            target={{ deckId: id }}
            already={labels.folders.map((folder) => folder.id)}
          />
        )}
        {kind === "account" && cards.length > 0 && <CopyDeck deckId={id} />}
        {kind === "account" && cards.length > 0 && (
          <ButtonDownload href={`/api/decks/${id}/anki`}>{exportTexts("anki")}</ButtonDownload>
        )}
        {publication?.public && deck.creator && (
          <ButtonLink href={`/decks/${id}/report`} variant="ghost">
            {reports("report")}
          </ButtonLink>
        )}
        {deck.erased_in_days !== null && !deck.creator && !deck.kept && (
          <CancelDeletion deckId={id} />
        )}
      </div>
      {/* Même sans carte : la liste garde le bouton qui annule la dernière suppression. */}
      <CardList
        cards={cards}
        labels={labels.cards}
        mine={mine}
        shared={deck.shared}
        canEdit={deck.right !== "read"}
        canCopy={kind === "account"}
        canReport={kind === "account" && deck.erased_in_days === null}
        // Déplacer demande la gestion des deux decks (D-100).
        moveTo={
          MANAGERS.includes(deck.right)
            ? allDecks
                .filter((other) => other.id !== id && MANAGERS.includes(other.right))
                .map(({ id, name }) => ({ id, name }))
            : undefined
        }
      />
      {deck.right === "create" && <DeckActions deckId={id} />}
    </Screen>
  );
}
