"use client";

import { useTranslations } from "next-intl";
import { useEffect, useEffectEvent, useRef, useState } from "react";
import { Button, ButtonLink } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt } from "@/lib/api/refusal";
import { openReview, sourcePage } from "@/lib/review/open";
import { newRatingId, nextCard, withCard, withoutCard } from "@/lib/review/queue";
import { GRADES, SIZES, type Grade, type Mode, type Review, type Source } from "@/lib/review/types";
import { useAction } from "@/lib/use-send";
import { Ended } from "./ended";
import { GradesExplained } from "./grades-explained";
import { ReviewCard } from "./review-card";

type Props = {
  source: Source;
  review: Review;
  mode: Mode;
  onBegin: (mode: Mode, size?: number) => Promise<void>;
};

export function ReviewSession({ source, review, mode, onBegin }: Props) {
  const t = useTranslations("Review");
  const errors = useTranslations("Errors");
  const total = review.cards.length;
  const [explained, setExplained] = useState(!review.first_time || total === 0);
  const [queue, setQueue] = useState(review.cards);
  const [current, setCurrent] = useState(review.cards.at(0));
  const [answerShown, setAnswerShown] = useState(false);
  const [ratings, setRatings] = useState<string[]>([]);
  const [after, setAfter] = useState<Omit<Review, "cards">>(review);
  // Change à chaque carte présentée, même si la même revient aussitôt.
  const [turn, setTurn] = useState(0);
  const unsent = useRef<{ card: Review["cards"][number]; grade: Grade; id: string }>(undefined);

  function present(cards: Review["cards"], card: Review["cards"][number] | undefined) {
    setQueue(cards);
    setCurrent(card);
    setAnswerShown(false);
    setTurn((count) => count + 1);
  }

  const { run, refusal } = useAction(async (action: Grade | "undo") => {
    if (action === "undo") {
      const last = ratings.at(-1);
      if (!last) return;
      const { data, refusal } = await attempt(
        browserApi.DELETE("/api/ratings/{rating_id}", { params: { path: { rating_id: last } } }),
      );
      if (refusal) return refusal;
      setRatings(ratings.slice(0, -1));
      present(withCard(queue, data), data);
      return;
    }

    if (!current) return;
    // Après une coupure, la même note repart avec le même identifiant : elle ne compte qu'une fois.
    if (unsent.current?.card !== current || unsent.current.grade !== action) {
      unsent.current = { card: current, grade: action, id: newRatingId() };
    }
    const { id } = unsent.current;
    const { data, refusal } = await attempt(
      browserApi.POST("/api/ratings", { body: { id, card_id: current.id, part: current.part, grade: action } }),
    );
    if (refusal) return refusal;
    unsent.current = undefined;
    // En bachotage, une carte hésitante revient aussi, jusqu'à « bien » ou « facile » (D-58).
    const comesBack = data.again_at || (mode === "cram" && action === "hard");
    const rest = comesBack ? withCard(queue, data) : withoutCard(queue, data);
    if (rest.length === 0) {
      const { data } = await openReview(source, { mode: "due", size: SIZES[0] });
      if (data) setAfter(data);
    }
    setRatings([...ratings, id]);
    present(rest, nextCard(rest, Date.now()));
  });

  const onKeyDown = useEffectEvent((event: KeyboardEvent) => {
    const target = event.target instanceof Element ? event.target : null;
    if (!explained || !current || event.repeat || event.ctrlKey || event.metaKey || event.altKey)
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
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
      <div className="flex flex-wrap gap-3">
        {!current && (
          <ButtonLink href={sourcePage(source)} variant="secondary">
            {source.deckId ? t("backToDeck") : t("finish")}
          </ButtonLink>
        )}
        {total > 0 && (
          <Button variant="ghost" disabled={ratings.length === 0} onClick={() => run("undo")}>
            {t("undo")}
          </Button>
        )}
      </div>
    </>
  );
}
