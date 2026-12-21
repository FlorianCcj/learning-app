import { useTranslations } from "next-intl";
import { useEffect, useId, useRef } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import type { components } from "@/lib/api/schema";

type CardToReview = components["schemas"]["ReviewCardAnswer"];
export type Grade = components["schemas"]["GradeName"];

/** Dans l'ordre des touches 1 à 4 (D-57). */
export const GRADES = ["again", "hard", "good", "easy"] as const satisfies readonly Grade[];

type Props = {
  card: CardToReview;
  position: string;
  answerShown: boolean;
  onShowAnswer: () => void;
  onGrade: (grade: Grade) => void;
};

export function ReviewCard({ card, position, answerShown, onShowAnswer, onGrade }: Props) {
  const t = useTranslations("Review");
  const question = useId();

  return (
    <>
      <Card paper className="flex min-h-48 flex-col gap-4 whitespace-pre-wrap wrap-anywhere">
        <span className="text-sm text-muted">{position}</span>
        <p id={question} className="text-xl font-semibold">
          {card.front}
        </p>
        {/* Toujours présent : un lecteur d'écran n'annonce que ce qui change (D-83). */}
        <div aria-live="polite">
          {answerShown && <p className="border-t border-border pt-4 text-lg">{card.back}</p>}
        </div>
      </Card>
      {answerShown ? (
        <Grades card={card} onGrade={onGrade} />
      ) : (
        <Button autoFocus aria-describedby={question} onClick={onShowAnswer}>
          {t("showAnswer")}
        </Button>
      )}
    </>
  );
}

function Grades({ card, onGrade }: Pick<Props, "card" | "onGrade">) {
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
        const { unit, count } = card.returns[grade];
        return (
          <Button
            key={grade}
            variant="secondary"
            aria-keyshortcuts={String(index + 1)}
            className="flex-col gap-1"
            onClick={() => onGrade(grade)}
          >
            <span>{t(`grades.${grade}`)}</span>{" "}
            <span className="text-sm font-normal text-muted">{t(`in.${unit}`, { count })}</span>
            <kbd aria-hidden="true" className="hidden text-xs text-muted sm:inline">
              {index + 1}
            </kbd>
          </Button>
        );
      })}
    </div>
  );
}
