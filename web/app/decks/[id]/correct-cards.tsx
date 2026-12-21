"use client";

import { useTranslations } from "next-intl";
import { useEffect, useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { ChoiceField, TextAreaField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, type Refusal } from "@/lib/api/refusal";
import type { Correction } from "@/lib/api/selection";
import { useSend } from "@/lib/use-send";
import type { CardShown } from "./card-list";

/** Au-delà, la fenêtre devient trop longue pour s'y retrouver. */
const MAX_AT_ONCE = 50;

type Change = "meaning" | "minor";
type Draft = { front: string; back: string; change?: Change };
type Props = {
  cards: CardShown[];
  onSave: (corrections: Correction[]) => Promise<Refusal | undefined>;
};

/** Corriger plusieurs cartes d'un coup, en disant qui repartira de zéro (D-104). */
export function CorrectCards(props: Props) {
  const t = useTranslations("CardList");
  const texts = useTranslations("CorrectCards");
  // Les cartes du moment où la fenêtre s'ouvre : une mise à jour de la page ne les change pas.
  const [cards, setCards] = useState<CardShown[]>();
  if (props.cards.length > MAX_AT_ONCE)
    return <p>{texts("tooMany", { limit: MAX_AT_ONCE })}</p>;
  return (
    <>
      <Button variant="secondary" onClick={() => setCards(props.cards)}>
        {t("correct")}
      </Button>
      {cards && <CorrectDialog {...props} cards={cards} onClose={() => setCards(undefined)} />}
    </>
  );
}

function CorrectDialog({ cards, onSave, onClose }: Props & { onClose: () => void }) {
  const t = useTranslations("CorrectCards");
  const edit = useTranslations("EditCard");
  const editor = useTranslations("CardEditor");
  const errors = useTranslations("Errors");
  const [forAll, setForAll] = useState<Change>("meaning");
  const [drafts, setDrafts] = useState<Record<string, Draft>>(() =>
    Object.fromEntries(cards.map(({ id, front, back }) => [id, { front, back }])),
  );
  const choices = [
    { value: "meaning" as const, label: edit("meaning") },
    { value: "minor" as const, label: edit("minor") },
  ];

  const changed = cards.filter(
    ({ id, front, back }) => drafts[id].front !== front || drafts[id].back !== back,
  );
  const changeOf = (id: string) => drafts[id].change ?? forAll;
  const startOver = changed.filter(({ id }) => changeOf(id) === "meaning").map(({ id }) => id);
  const people = usePeople(startOver);

  const { onSubmit, refusal } = useSend(async () => {
    if (changed.length === 0) return;
    const refusal = await onSave(
      changed.map(({ id, kind, version }) => ({
        id,
        kind,
        version,
        front: drafts[id].front,
        back: drafts[id].back,
        new_meaning: changeOf(id) === "meaning",
      })),
    );
    if (!refusal) onClose();
    return refusal;
  });
  const write = (id: string, text: Partial<Draft>) =>
    setDrafts((current) => ({ ...current, [id]: { ...current[id], ...text } }));

  return (
    <Dialog title={t("title", { count: cards.length })} onClose={onClose}>
      <form onSubmit={onSubmit} noValidate className="flex flex-col gap-5">
        <ChoiceField
          label={t("forAll")}
          options={choices}
          value={forAll}
          onChange={setForAll}
        />
        {cards.map(({ id, kind }, index) => {
          const isChanged = changed.some((card) => card.id === id);
          const cloze = kind === "cloze";
          return (
            <fieldset key={id} className="flex flex-col gap-3 border-t border-border pt-3">
              <legend className="font-semibold">{t("card", { position: index + 1 })}</legend>
              {isChanged && (
                <div>
                  <Badge>{t("changed")}</Badge>
                </div>
              )}
              <TextAreaField
                label={cloze ? editor("text") : editor("front")}
                value={drafts[id].front}
                onChange={({ target }) => write(id, { front: target.value })}
              />
              <TextAreaField
                label={cloze ? editor("extra") : editor("back")}
                value={drafts[id].back}
                onChange={({ target }) => write(id, { back: target.value })}
              />
              {isChanged && (
                <ChoiceField
                  label={t("forThis")}
                  options={choices}
                  value={changeOf(id)}
                  onChange={(change) => write(id, { change })}
                />
              )}
            </fieldset>
          );
        })}
        <p role="status">
          {changed.length === 0
            ? t("nothing")
            : startOver.length === 0
              ? edit("keep")
              : people !== undefined && edit("startOver", { count: people })}
        </p>
        {refusal && (
          <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
        )}
        <div className="flex flex-wrap gap-3">
          <Button type="submit">{t("save", { count: changed.length })}</Button>
          <Button variant="ghost" onClick={onClose}>
            {edit("cancel")}
          </Button>
        </div>
      </form>
    </Dialog>
  );
}

/** Combien de personnes repartiront de zéro sur au moins une de ces cartes. */
function usePeople(cardIds: string[]): number | undefined {
  const key = cardIds.join(",");
  const [known, setKnown] = useState<{ key: string; count: number }>();
  useEffect(() => {
    if (!key) return;
    let wanted = true;
    void attempt(
      browserApi.POST("/api/selection/reviewers", { body: { card_ids: key.split(",") } }),
    ).then(({ data }) => {
      if (wanted && data) setKnown({ key, count: data.count });
    });
    return () => {
      wanted = false;
    };
  }, [key]);
  return known?.key === key ? known.count : undefined;
}
