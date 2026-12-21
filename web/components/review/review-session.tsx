"use client";

import { useTranslations } from "next-intl";
import { useEffect, useEffectEvent, useState } from "react";
import { CopyCard } from "@/components/cards/copy-card";
import { ReportError } from "@/components/cards/report-error";
import { Button, ButtonLink } from "@/components/ui/button";
import { Menu } from "@/components/ui/menu";
import { Message } from "@/components/ui/message";
import { openReview, sourcePage } from "@/lib/review/open";
import { newRatingId, nextCard, withCard, withoutCard } from "@/lib/review/queue";
import { ratings } from "@/lib/review/ratings";
import {
  GRADES,
  SIZES,
  type Grade,
  type Mode,
  type Review,
  type ReviewCard as CardToReview,
  type Source,
} from "@/lib/review/types";
import { useAction } from "@/lib/use-send";
import { Ended } from "./ended";
import { GradesExplained } from "./grades-explained";
import { ReviewCard } from "./review-card";
import { useErrorText } from "@/lib/use-error-text";

type Props = {
  source: Source;
  review: Review;
  mode: Mode;
  hasAccount: boolean;
  onBegin: (mode: Mode, size?: number) => Promise<void>;
};

/** La carte telle que l'app la connaît sans réponse de l'API : elle attend, ou elle est finie. */
function withoutAnswer(card: CardToReview, grade: Grade): CardToReview {
  const wait = card.returns?.again.unit === "minute" ? card.returns.again.count : 0;
  const again_at =
    grade === "again" ? new Date(Date.now() + wait * 60_000).toISOString() : null;
  return { ...card, returns: undefined, again_at };
}

export function ReviewSession({ source, review, mode, hasAccount, onBegin }: Props) {
  const t = useTranslations("Review");
  const actions = useTranslations("CardActions");
  const errorText = useErrorText();
  const total = review.cards.length;
  const [explained, setExplained] = useState(!review.first_time || total === 0);
  const [queue, setQueue] = useState<CardToReview[]>(review.cards);
  const [current, setCurrent] = useState<CardToReview | undefined>(review.cards.at(0));
  const [answerShown, setAnswerShown] = useState(false);
  // Les notes données, et la carte telle qu'elle était avant chacune.
  const [given, setGiven] = useState<{ id: string; before: CardToReview }[]>([]);
  // Inconnu quand le réseau est coupé à la fin de la session.
  const [after, setAfter] = useState<Omit<Review, "cards"> | undefined>(review);
  // Change à chaque carte présentée, même si la même revient aussitôt.
  const [turn, setTurn] = useState(0);

  function present(cards: CardToReview[], card: CardToReview | undefined) {
    setQueue(cards);
    setCurrent(card);
    setAnswerShown(false);
    setTurn((count) => count + 1);
  }

  const { run, refusal } = useAction(async (action: Grade | "undo") => {
    if (action === "undo") {
      const last = given.at(-1);
      if (!last) return;
      const sent = await ratings.deliver({ id: last.id, undo: true });
      if (sent?.refusal) return sent.refusal;
      const card = sent?.data ?? last.before;
      setGiven(given.slice(0, -1));
      present(withCard(queue, card), card);
      return;
    }

    if (!current) return;
    const id = newRatingId();
    const { id: card_id, part } = current;
    const sent = await ratings.deliver({ id, card_id, part, grade: action, at: Date.now() });
    if (sent?.refusal) return sent.refusal;
    // Sans réponse, la note partira plus tard et la session continue (D-101).
    const card = sent?.data ?? withoutAnswer(current, action);
    // En bachotage, une carte hésitante revient aussi, jusqu'à « bien » ou « facile » (D-58).
    const comesBack = card.again_at || (mode === "cram" && action === "hard");
    const rest = comesBack ? withCard(queue, card) : withoutCard(queue, card);
    if (rest.length === 0) {
      const next = sent && (await openReview(source, { mode: "due", size: SIZES[0] }));
      setAfter(next?.data);
    }
    setGiven([...given, { id, before: current }]);
    present(rest, nextCard(rest, Date.now()));
  });

  const onKeyDown = useEffectEvent((event: KeyboardEvent) => {
    const target = event.target instanceof Element ? event.target : null;
    if (
      !explained ||
      !current ||
      event.repeat ||
      event.ctrlKey ||
      event.metaKey ||
      event.altKey
    )
      return;
    if (target?.closest("input, select, textarea")) return;
    // La touche, pas le caractère : sur un clavier français, « 1 » s'écrit avec Majuscule.
    const grade = GRADES[Number(/^(?:Digit|Numpad)([1-4])$/.exec(event.code)?.[1]) - 1];
    if (grade && answerShown) void run(grade);
    // Sur un bouton ou un lien, Espace garde son effet habituel.
    if (event.code === "Space" && !answerShown && !target?.closest("button, a")) {
      event.preventDefault();
      setAnswerShown(true);
    }
  });
  useEffect(() => {
    const listener = (event: KeyboardEvent) => onKeyDown(event);
    document.addEventListener("keydown", listener);
    return () => document.removeEventListener("keydown", listener);
  }, []);

  if (!explained) return <GradesExplained onUnderstood={() => setExplained(true)} />;

  return (
    <>
      {mode === "cram" && current && <Message>{t("cramNote")}</Message>}
      {current ? (
        <ReviewCard
          key={turn}
          card={current}
          broughtBackAfter={review.brought_back_after ?? undefined}
          showDeck={!source.deckId}
          position={t("position", { position: total - queue.length + 1, total })}
          answerShown={answerShown}
          onShowAnswer={() => setAnswerShown(true)}
          onGrade={run}
        />
      ) : (
        <Ended reviewed={total} review={after} onBegin={onBegin} />
      )}
      {refusal && <Message kind="error">{errorText(refusal)}</Message>}
      {current && hasAccount && (
        <Menu key={`menu-${turn}`} title={actions("title")}>
          <ReportError cardId={current.id} />
          <CopyCard cardId={current.id} started />
        </Menu>
      )}
      <div className="flex flex-wrap gap-3">
        {!current && (
          <ButtonLink href={sourcePage(source)} variant="secondary">
            {source.deckId ? t("backToDeck") : t("finish")}
          </ButtonLink>
        )}
        {total > 0 && (
          <Button variant="ghost" disabled={given.length === 0} onClick={() => run("undo")}>
            {t("undo")}
          </Button>
        )}
      </div>
    </>
  );
}
