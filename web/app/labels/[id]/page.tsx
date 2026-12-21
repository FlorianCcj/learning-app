import type { Metadata } from "next";
import Link from "next/link";
import { getTranslations } from "next-intl/server";
import { getLabel, getMe, getReview } from "@/app/decks/data";
import { folderName } from "@/components/labels/folder-name";
import { TakeOut } from "@/components/labels/take-out";
import { Screen } from "@/components/screen";
import { Badge } from "@/components/ui/badge";
import { ButtonLink } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { ReviewChoice } from "@/app/decks/[id]/review-choice";
import { LabelActions } from "./label-actions";

const EDITORS = ["edit", "manage", "own", "create"];
const MANAGERS = ["manage", "own", "create"];

export async function generateMetadata({
  params,
}: PageProps<"/labels/[id]">): Promise<Metadata> {
  const [t, label] = await Promise.all([
    getTranslations("Folders"),
    getLabel((await params).id),
  ]);
  return { title: folderName(t, label) };
}

/** Une étiquette, que je suis seul à voir, ou un dossier, partagé (D-69). */
export default async function LabelPage({ params }: PageProps<"/labels/[id]">) {
  const { id } = await params;
  const [t, folders, access, shared, decks, review, label, { counts }, { kind }] =
    await Promise.all([
      getTranslations("Labels"),
      getTranslations("Folders"),
      getTranslations("Access"),
      getTranslations("SharedCards"),
      getTranslations("Decks"),
      getTranslations("Review"),
      getLabel(id),
      getReview({ labelId: id }, { mode: "due", size: 1 }),
      getMe(),
    ]);
  const empty = label.decks.length + label.cards.length === 0;
  // Dans une étiquette, je retire ce que je veux ; dans un dossier, il faut l'éditer.
  const canTakeOut = !label.shared || EDITORS.includes(label.right);
  const addedBy = (item: string) =>
    label.added_by[item] && folders("addedBy", { name: `@${label.added_by[item]}` });

  return (
    <Screen title={folderName(folders, label)} back={{ href: "/decks", label: decks("title") }}>
      {label.shared ? (
        <div className="flex flex-col gap-2">
          <div className="flex flex-wrap items-center gap-3">
            <Badge icon="folder">{folders("title")}</Badge>
            <Badge>{access(`rights.${label.right}`)}</Badge>
          </div>
          <p>{folders("about")}</p>
          {EDITORS.includes(label.right) && (
            <p>{folders("persons", { count: label.persons })}</p>
          )}
        </div>
      ) : (
        <p>{t("mineOnly")}</p>
      )}
      {label.shared && kind === "account" && (
        <ReviewChoice labelId={id} inReview={label.in_review} />
      )}
      {empty ? (
        <p>{label.shared ? folders("empty") : t("empty")}</p>
      ) : (
        <>
          <p>
            {review("due", { count: counts.due })}
            {", "}
            {review("learnCounts", { fresh: counts.new, fragile: counts.fragile })}
          </p>
          <div>
            <ButtonLink href={`/labels/${id}/review`} icon="review">
              {label.shared ? folders("review") : t("review")}
            </ButtonLink>
          </div>
        </>
      )}
      {label.decks.length > 0 && (
        <section className="flex flex-col gap-3">
          <h2 className="text-xl">{decks("title")}</h2>
          <ul className="flex flex-col gap-3">
            {label.decks.map((deck) => (
              <li key={deck.id}>
                <Card className="flex flex-wrap items-center justify-between gap-3">
                  <div className="flex min-w-0 flex-col gap-1">
                    <Link
                      href={`/decks/${deck.id}`}
                      className="font-semibold underline wrap-anywhere"
                    >
                      {deck.name}
                    </Link>
                    <span className="text-sm text-muted">
                      {[decks("count", { count: deck.card_count }), addedBy(deck.id)]
                        .filter(Boolean)
                        .join(" · ")}
                    </span>
                  </div>
                  {(canTakeOut || MANAGERS.includes(deck.right)) && (
                    <TakeOut
                      labelId={id}
                      item={{ deckId: deck.id }}
                      name={deck.name}
                      tag={!label.shared}
                    />
                  )}
                </Card>
              </li>
            ))}
          </ul>
        </section>
      )}
      {label.cards.length > 0 && (
        <section className="flex flex-col gap-3">
          <h2 className="text-xl">{t("cards")}</h2>
          <ul className="flex flex-col gap-3 wrap-anywhere">
            {label.cards.map((card) => (
              <li key={card.id}>
                <Card className="flex flex-wrap items-center justify-between gap-3">
                  <div className="flex min-w-0 flex-col gap-1">
                    <span className="font-semibold">{card.front}</span>
                    <span className="text-sm text-muted">
                      {[card.deck_name ?? shared("title"), addedBy(card.id)]
                        .filter(Boolean)
                        .join(" · ")}
                    </span>
                  </div>
                  {(canTakeOut || card.can_manage) && (
                    <TakeOut
                      labelId={id}
                      item={{ cardId: card.id }}
                      name={card.front}
                      tag={!label.shared}
                    />
                  )}
                </Card>
              </li>
            ))}
          </ul>
        </section>
      )}
      {kind === "account" && MANAGERS.includes(label.right) && (
        <div>
          <ButtonLink href={`/labels/${id}/access`} variant="secondary" icon="folder">
            {label.shared ? folders("share") : folders("shareTag")}
          </ButtonLink>
        </div>
      )}
      <LabelActions
        labelId={id}
        name={label.name}
        shared={label.shared}
        persons={label.persons}
        canRename={["own", "create"].includes(label.right)}
        isCreator={label.right === "create"}
      />
    </Screen>
  );
}
