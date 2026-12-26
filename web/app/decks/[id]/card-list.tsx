"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { LabelEditor } from "@/components/labels/label-editor";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { ConfirmButton } from "@/components/ui/confirm";
import { CheckboxField, ChoiceField, TextField } from "@/components/ui/field";
import { Markdown } from "@/components/ui/markdown";
import { Message } from "@/components/ui/message";
import { Tags } from "@/components/ui/tags";
import type { Refusal } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { isRefusal, onSelection, type Outcome } from "@/lib/api/selection";
import { matches } from "@/lib/search";
import { CardActions } from "./card-actions";
import { CorrectCards } from "./correct-cards";
import { MoveCards } from "./move-cards";
import { useErrorText } from "@/lib/use-error-text";

export type CardShown = components["schemas"]["CardAnswer"];

const FILTERS = ["all", "new", "due", "suspended"] as const;
type Filter = (typeof FILTERS)[number];
const suspended = (card: CardShown) => card.suspended || card.suspended_for_all;
const KEEPS: Record<Filter, (card: CardShown) => boolean> = {
  all: () => true,
  new: (card) => !card.started && !suspended(card),
  due: (card) => card.due && !suspended(card),
  suspended,
};

/** Un deck de plusieurs milliers de cartes reste rapide à ouvrir : on en montre autant à la fois. */
const SHOWN_AT_ONCE = 100;

type Done = keyof typeof onSelection;
/** La dernière action faite. `refusal` : son annulation a échoué. */
type Last = { action: Done; outcome: Outcome; refusal?: Refusal };
const canUndo = ({ action, outcome }: Last) => action === "delete" && outcome.done.length > 0;
/** Les annulations échouées pendant qu'une autre suppression a son bouton, chacune par ses cartes. */
type Failed = ReadonlyMap<string[], Outcome | Refusal>;

function withAnswer(failed: Failed, cards: string[], result: Outcome | Refusal): Failed {
  const next = new Map(failed);
  if (isRefusal(result) || result.kept.length > 0) next.set(cards, result);
  else next.delete(cards);
  return next;
}

type Props = {
  cards: CardShown[];
  /** Mes étiquettes par carte, puis toutes les miennes. */
  labels: Record<string, string[]>;
  mine: string[];
  shared: boolean;
  canEdit: boolean;
  /** Copier demande un compte. */
  canCopy: boolean;
  canReport: boolean;
  /** De qui vient chaque carte, quand elles n'ont pas de deck commun. */
  creators?: Record<string, string>;
  /** Les autres decks que je gère. Absent si je ne gère pas celui-ci. */
  moveTo?: { id: string; name: string }[];
};

/** Chercher des cartes, et agir sur une ou plusieurs à la fois (D-100). */
export function CardList({
  cards,
  labels,
  mine,
  shared,
  canEdit,
  canCopy,
  canReport,
  creators,
  moveTo,
}: Props) {
  const t = useTranslations("CardList");
  const errorText = useErrorText();
  const router = useRouter();
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState<Filter>("all");
  const [limit, setLimit] = useState(SHOWN_AT_ONCE);
  const [choosing, setChoosing] = useState(false);
  const [chosen, setChosen] = useState<ReadonlySet<string>>(new Set());
  // Ensemble : la réponse d'une annulation va dans l'un ou l'autre, selon ce qui est affiché alors.
  const [{ last, failed }, setShown] = useState<{ last?: Last; failed: Failed }>({
    failed: new Map(),
  });
  /** Les suppressions dont l'annulation attend sa réponse, chacune par ses cartes. */
  const undoing = useRef(new Set<string[]>());

  const found = cards.filter(
    (card) => KEEPS[filter](card) && matches(query, [card.front, card.back]),
  );
  // Une carte choisie puis cachée par la recherche reste choisie : le compte le dit.
  const selected = cards.filter(({ id }) => chosen.has(id));
  const ids = selected.map(({ id }) => id);

  useEffect(() => {
    if (!last?.outcome.undoSeconds) return;
    const timer = setTimeout(
      () => setShown(({ failed }) => ({ failed })),
      last.outcome.undoSeconds * 1000,
    );
    return () => clearTimeout(timer);
  }, [last]);

  async function run(
    action: Done,
    sending: Promise<Outcome | Refusal>,
  ): Promise<Refusal | undefined> {
    const result = await sending;
    if (isRefusal(result)) return result;
    setShown(({ failed }) => ({
      last: { action, outcome: result },
      failed: result.done.length > 0 ? new Map() : failed,
    }));
    setChosen(new Set());
    router.refresh();
  }

  /** Une seule demande à la fois par suppression : une autre s'annule sans attendre. */
  async function undo(deletion: Last) {
    const cards = deletion.outcome.done;
    if (undoing.current.has(cards)) return;
    undoing.current.add(cards);
    // Le délai s'arrête dès l'envoi : après un échec, le bouton doit encore être là pour réessayer.
    const kept = { ...deletion, outcome: { ...deletion.outcome, undoSeconds: undefined } };
    setShown(({ failed }) => ({ last: kept, failed }));
    try {
      const result = await onSelection.restore(cards);
      const answer: Last = isRefusal(result)
        ? { ...kept, refusal: result }
        : { action: "restore", outcome: result };
      // Une autre suppression faite entre-temps garde son bouton, son délai et son erreur : l'échec
      // s'affiche dessous, tout de suite, car l'API n'accepte bientôt plus de remettre la carte.
      setShown(({ last, failed }) =>
        last && canUndo(last) && last.outcome.done !== cards
          ? { last, failed: withAnswer(failed, cards, result) }
          : { last: answer, failed },
      );
      if (!isRefusal(result)) router.refresh();
    } finally {
      undoing.current.delete(cards);
    }
  }

  /** Un nouvel essai, sans toucher à la suppression qui a son bouton. */
  async function retry(cards: string[]) {
    if (undoing.current.has(cards)) return;
    undoing.current.add(cards);
    try {
      const result = await onSelection.restore(cards);
      setShown(({ last, failed }) => ({ last, failed: withAnswer(failed, cards, result) }));
      if (!isRefusal(result)) router.refresh();
    } finally {
      undoing.current.delete(cards);
    }
  }

  /** Une autre action est faite : les annulations qui ont échoué ne sont plus proposées. */
  const dropFailedUndo = () =>
    setShown(({ last }) => ({ last: last?.refusal ? undefined : last, failed: new Map() }));

  function choose(id: string, wanted: boolean) {
    const next = new Set(chosen);
    if (wanted) next.add(id);
    else next.delete(id);
    setChosen(next);
  }

  // La dernière carte partie, il ne reste que ce qui vient d'être fait, et de quoi l'annuler.
  const empty = cards.length === 0;
  if (empty && !last && failed.size === 0) return null;

  return (
    <section className="flex flex-col gap-5">
      {!empty && (
        <div className="flex flex-col gap-3">
          <TextField
            type="search"
            label={t("search")}
            value={query}
            onChange={({ target }) => setQuery(target.value)}
            autoComplete="off"
          />
          <ChoiceField
            label={t("show")}
            options={FILTERS.map((value) => ({ value, label: t(`filters.${value}`) }))}
            value={filter}
            onChange={setFilter}
          />
          <div className="flex flex-wrap items-center gap-3">
            <p role="status">{t("found", { count: found.length })}</p>
            <Button
              variant="ghost"
              aria-expanded={choosing}
              onClick={() => {
                setChoosing(!choosing);
                setChosen(new Set());
              }}
            >
              {choosing ? t("stop") : t("choose")}
            </Button>
          </div>
        </div>
      )}
      {!empty && choosing && (
        <div className="flex flex-col gap-3">
          <div className="flex flex-wrap items-center gap-3">
            <p role="status" className="font-semibold">
              {t("chosen", { count: ids.length })}
            </p>
            <Button
              variant="ghost"
              onClick={() => setChosen(new Set([...chosen, ...found.map(({ id }) => id)]))}
            >
              {t("chooseAll")}
            </Button>
          </div>
          {ids.length > 0 && (
            <div className="flex flex-wrap gap-3">
              {canEdit && (
                <CorrectCards
                  cards={selected}
                  onSave={(corrections) => run("correct", onSelection.correct(corrections))}
                />
              )}
              {moveTo && (
                <MoveCards
                  decks={moveTo}
                  onMove={(deck) => run("move", onSelection.move(ids, deck))}
                />
              )}
              <LabelEditor
                target={{
                  save: async (names) => {
                    const result = await onSelection.label(ids, names);
                    if (isRefusal(result)) return result;
                    if (result.done.length > 0) dropFailedUndo();
                    if (result.kept.length > 0) return result.kept[0].refusal;
                  },
                }}
                current={[]}
                mine={mine}
              />
              <ConfirmButton
                label={t("suspend")}
                variant="secondary"
                onConfirm={() => run("suspend", onSelection.suspend(ids))}
              >
                {t("suspendWarning", { count: ids.length })}
              </ConfirmButton>
              <ConfirmButton
                label={t("delete")}
                onConfirm={() => run("delete", onSelection.delete(ids))}
              >
                {t("deleteWarning", { count: ids.length })}
              </ConfirmButton>
            </div>
          )}
        </div>
      )}
      <div role="status" className="flex flex-col gap-3">
        {last && (
          <>
            {last.outcome.done.length > 0 && last.action !== "label" && (
              <Message>{t(`done.${last.action}`, { count: last.outcome.done.length })}</Message>
            )}
            {last.outcome.kept.map(({ refusal, count }) => (
              <Message key={refusal.code} kind="warning">
                {t("kept", { count, reason: errorText(refusal) })}
              </Message>
            ))}
          </>
        )}
      </div>
      {last && canUndo(last) && (
        <div className="flex flex-col items-start gap-3">
          <Button variant="secondary" onClick={() => undo(last)}>
            {t("undo")}
          </Button>
          {last.refusal && <Message kind="error">{errorText(last.refusal)}</Message>}
        </div>
      )}
      {[...failed].map(([cards, result]) => (
        <div key={cards[0]} className="flex flex-col items-start gap-3">
          {(isRefusal(result) ? [{ refusal: result, count: cards.length }] : result.kept).map(
            ({ refusal, count }) => (
              <Message key={refusal.code} kind="error">
                {t("notRestored", { count, reason: errorText(refusal) })}
              </Message>
            ),
          )}
          {isRefusal(result) && (
            <Button variant="secondary" onClick={() => retry(cards)}>
              {t("retry")}
            </Button>
          )}
        </div>
      ))}
      {!empty && (
        <ul className="flex flex-col gap-3 wrap-anywhere">
          {found.slice(0, limit).map((card) => (
            <li key={card.id}>
              <CardRow
                card={card}
                labels={labels[card.id] ?? []}
                mine={mine}
                shared={shared}
                canCopy={canCopy}
                canReport={canReport}
                creator={creators?.[card.id]}
                chosen={choosing ? chosen.has(card.id) : undefined}
                onChoose={(wanted) => choose(card.id, wanted)}
                onDelete={() => run("delete", onSelection.delete([card.id]))}
                onDone={dropFailedUndo}
              />
            </li>
          ))}
        </ul>
      )}
      {found.length > limit && (
        <div>
          <Button variant="secondary" onClick={() => setLimit(limit + SHOWN_AT_ONCE)}>
            {t("more")}
          </Button>
        </div>
      )}
    </section>
  );
}

type RowProps = {
  card: CardShown;
  labels: string[];
  mine: string[];
  shared: boolean;
  canCopy: boolean;
  canReport: boolean;
  creator?: string;
  /** Absent quand on ne choisit pas de cartes. */
  chosen?: boolean;
  onChoose: (wanted: boolean) => void;
  onDelete: () => Promise<Refusal | undefined>;
  onDone: () => void;
};

function CardRow({
  card,
  labels,
  mine,
  shared,
  canCopy,
  canReport,
  creator,
  chosen,
  onChoose,
  onDelete,
  onDone,
}: RowProps) {
  const t = useTranslations("Deck");
  const list = useTranslations("CardList");
  const editor = useTranslations("CardEditor");
  const copy = useTranslations("Copy");
  const badges = [
    card.suspended && t("suspended"),
    card.suspended_for_all &&
      (card.suspended_by
        ? t("suspendedForAllBy", { name: card.suspended_by })
        : t("suspendedForAll")),
    card.kind !== "one_way" && editor(`kinds.${card.kind}`),
  ].filter((text) => typeof text === "string");

  return (
    <Card className="flex flex-col gap-2">
      {chosen !== undefined && (
        <CheckboxField
          label={list("chooseThis")}
          checked={chosen}
          onChange={({ target }) => onChoose(target.checked)}
        />
      )}
      {badges.map((text) => (
        <div key={text}>
          <Badge>{text}</Badge>
        </div>
      ))}
      <div className="font-semibold">
        <Markdown>{card.front}</Markdown>
      </div>
      {card.back && <Markdown>{card.back}</Markdown>}
      {creator && <p className="text-sm text-muted">{t("by", { name: creator })}</p>}
      {card.copied_from !== null && (
        <p className="text-sm text-muted">
          {card.copied_from ? copy("from", { name: card.copied_from }) : copy("fromHidden")}
        </p>
      )}
      <Tags tags={labels.map((name) => ({ name }))} />
      {chosen === undefined && (
        <CardActions
          cardId={card.id}
          suspended={card.suspended}
          started={card.started}
          labels={labels}
          mine={mine}
          canEdit={card.can_edit}
          canDelete={card.can_delete}
          canShare={card.can_manage}
          canCopy={canCopy}
          canReport={canReport}
          forAll={
            card.can_manage && (shared || card.suspended_for_all)
              ? { suspended: card.suspended_for_all }
              : undefined
          }
          onDelete={onDelete}
          onDone={onDone}
        />
      )}
    </Card>
  );
}
