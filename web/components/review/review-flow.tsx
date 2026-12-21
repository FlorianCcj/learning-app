"use client";

import { useTranslations } from "next-intl";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import { useAction } from "@/lib/use-send";
import { openReview } from "@/lib/review/open";
import { SIZES, type Mode, type Review, type Source } from "@/lib/review/types";
import { LearnForm } from "./learn-form";
import { ReviewSession } from "./review-session";

type Props = {
  source: Source;
  /** Ce que la page a chargé : la session elle-même, ou de quoi choisir. */
  review: Review;
  mode: Mode;
  /** Copier une carte et signaler une erreur demandent un compte. */
  hasAccount: boolean;
};

/** Enchaîne : choisir sa session, la faire, en choisir une autre. */
export function ReviewFlow({ source, review, mode, hasAccount }: Props) {
  const t = useTranslations("Review");
  const errors = useTranslations("Errors");
  const [current, setCurrent] = useState({
    key: 0,
    review,
    mode,
    // Apprendre : on dit d'abord combien. Révision du jour : seulement s'il y en a beaucoup (D-93).
    chosen: mode === "cram" || (mode === "due" && review.counts.due <= SIZES[0]),
  });

  const { run: begin, refusal } = useAction(async (mode: Mode, size?: number) => {
    const { data, refusal } = await openReview(source, { mode, size });
    if (refusal) return refusal;
    setCurrent(({ key }) => ({ key: key + 1, review: data, mode, chosen: true }));
  });

  const { counts } = current.review;
  return (
    <>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
      {current.chosen ? (
        <ReviewSession
          key={current.key}
          source={source}
          review={current.review}
          mode={current.mode}
          hasAccount={hasAccount}
          onBegin={begin}
        />
      ) : current.mode === "learn" ? (
        <LearnForm review={current.review} onBegin={begin} />
      ) : (
        <>
          <p className="text-xl font-semibold">{t("due", { count: counts.due })}</p>
          <p>{t("chooseSize")}</p>
          <div className="flex flex-wrap gap-3">
            {SIZES.filter((size) => size < counts.due).map((size) => (
              <Button
                key={size}
                variant={size === SIZES[0] ? "primary" : "secondary"}
                onClick={() => begin("due", size)}
              >
                {t("size", { count: size })}
              </Button>
            ))}
            <Button variant="secondary" onClick={() => begin("due")}>
              {t("all")}
            </Button>
          </div>
        </>
      )}
    </>
  );
}
