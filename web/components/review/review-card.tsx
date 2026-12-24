import { useTranslations } from "next-intl";
import { useEffect, useId, useRef } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Markdown } from "@/components/ui/markdown";
import { GRADES, type Grade, type ReviewCard as CardToReview } from "@/lib/review/types";

type Props = {
  card: CardToReview;
  /** Quand la session mêle plusieurs decks. */
  showDeck: boolean;
  position: string;
  answerShown: boolean;
  /** Examen : une carte qui reviendrait après ce nombre de jours revient avant la date. */
  broughtBackAfter?: number;
  onShowAnswer: () => void;
  onGrade: (grade: Grade) => void;
};

export function ReviewCard({
  card,
  showDeck,
  position,
  answerShown,
  broughtBackAfter,
  onShowAnswer,
  onGrade,
}: Props) {
  const t = useTranslations("Review");
  const shared = useTranslations("SharedCards");
  const question = useId();

  return (
    <>
      <Card paper className="flex min-h-48 flex-col gap-4 wrap-anywhere">
        <div className="flex flex-wrap justify-between gap-x-4 text-sm text-muted">
          {showDeck && <span>{card.deck_name ?? shared("title")}</span>}
          <span>{position}</span>
        </div>
        <div id={question} className="text-xl font-semibold">
          <Markdown>{card.front}</Markdown>
        </div>
        {/* Toujours présent : un lecteur d'écran n'annonce que ce qui change (D-83). */}
        <div aria-live="polite">
          {answerShown && (
            <div className="flex flex-col gap-4 border-t border-border pt-4 text-lg">
              <Markdown>{card.back}</Markdown>
              {card.extra && <Markdown>{card.extra}</Markdown>}
            </div>
          )}
        </div>
      </Card>
      {answerShown ? (
        <Grades card={card} broughtBackAfter={broughtBackAfter} onGrade={onGrade} />
      ) : (
        <Button autoFocus aria-describedby={question} onClick={onShowAnswer}>
          {t("showAnswer")}
        </Button>
      )}
    </>
  );
}

function Grades({
  card,
  broughtBackAfter = Infinity,
  onGrade,
}: Pick<Props, "card" | "broughtBackAfter" | "onGrade">) {
  const t = useTranslations("Review");
  const group = useRef<HTMLDivElement>(null);
  // Le bouton « Voir la réponse » vient de disparaître : le focus passe aux notes.
  useEffect(() => group.current?.focus(), []);

  return (
    <div
      ref={group}
      role="group"
      aria-label={t("yourGrade")}
      tabIndex={-1}
      className="grid grid-cols-2 gap-3 sm:grid-cols-4"
    >
      {GRADES.map((grade, index) => {
        const { unit, count } = card.returns?.[grade] ?? {};
        const wait =
          unit === "day" && count !== undefined && count >= broughtBackAfter
            ? t("beforeExam")
            : unit && t(`in.${unit}`, { count: count ?? 0 });
        return (
          <Button
            key={grade}
            variant="secondary"
            aria-keyshortcuts={String(index + 1)}
            className="flex-col gap-1"
            onClick={() => onGrade(grade)}
          >
            <span>{t(`grades.${grade}`)}</span>{" "}
            {wait && <span className="text-sm font-normal text-muted">{wait}</span>}
            <kbd aria-hidden="true" className="hidden text-xs text-muted sm:inline">
              {index + 1}
            </kbd>
          </Button>
        );
      })}
    </div>
  );
}
