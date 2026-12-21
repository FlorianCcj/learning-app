import { useTranslations } from "next-intl";
import { useEffect, useRef } from "react";
import { Button } from "@/components/ui/button";
import { SIZES, type Mode, type Review } from "@/lib/review/types";
import { LearnForm } from "./learn-form";

type Props = {
  /** 0 : il n'y avait rien à réviser. */
  reviewed: number;
  /** Où j'en suis maintenant. Inconnu sans réseau. */
  review?: Omit<Review, "cards">;
  onBegin: (mode: Mode, size?: number) => Promise<void>;
};

/** Le bilan, puis une seule proposition : finir ce qui est dû, sinon apprendre, sinon bachoter. */
export function Ended({ reviewed, review, onBegin }: Props) {
  const t = useTranslations("Review");
  const title = useRef<HTMLHeadingElement>(null);
  // La dernière carte vient de disparaître : le focus, et donc l'annonce, passe au bilan.
  useEffect(() => title.current?.focus(), []);
  const next = review?.next_return;

  return (
    <>
      <div className="flex flex-col gap-2">
        <h2 ref={title} tabIndex={-1} className="text-2xl">
          {reviewed > 0 ? t("ended") : t("nothing")}
        </h2>
        {reviewed > 0 && <p>{t("reviewed", { count: reviewed })}</p>}
        {next && <p>{t(next.days === 1 ? "nextTomorrow" : "nextInDays", next)}</p>}
      </div>
      {review && <Next reviewed={reviewed} review={review} onBegin={onBegin} />}
    </>
  );
}

function Next({ reviewed, review, onBegin }: Props & Required<Pick<Props, "review">>) {
  const t = useTranslations("Review");
  const { counts } = review;
  return (
    <>
      {counts.due > 0 ? (
        <div className="flex flex-col items-start gap-3">
          <p>{t("stillDue", { count: counts.due })}</p>
          <Button onClick={() => onBegin("due", SIZES[0])}>{t("continue")}</Button>
        </div>
      ) : counts.new > 0 ? (
        <LearnForm review={review} onBegin={onBegin} />
      ) : (
        reviewed === 0 &&
        counts.fragile + counts.known > 0 && (
          <div>
            <Button onClick={() => onBegin("cram")}>{t("reviewAnyway")}</Button>
          </div>
        )
      )}
    </>
  );
}
