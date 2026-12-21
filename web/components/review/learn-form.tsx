"use client";

import { useTranslations } from "next-intl";
import { useRef } from "react";
import { Button } from "@/components/ui/button";
import { TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt } from "@/lib/api/refusal";
import { useSend } from "@/lib/use-send";
import { MAX_SIZE, type Mode, type Review } from "@/lib/review/types";

type Props = {
  review: Pick<Review, "counts" | "new_cards_per_session">;
  onBegin: (mode: Mode, size: number) => Promise<void>;
};

/** Propose des cartes nouvelles, puis fragiles. Le nombre choisi est repris ensuite (D-93). */
export function LearnForm({ review, onBegin }: Props) {
  const t = useTranslations("Review");
  const errors = useTranslations("Errors");
  const size = useRef<HTMLInputElement>(null);
  const { new: fresh, fragile } = review.counts;

  const { onSubmit, refusal } = useSend(async () => {
    const chosen = size.current?.valueAsNumber ?? review.new_cards_per_session;
    if (chosen !== review.new_cards_per_session) {
      const { refusal } = await attempt(
        browserApi
          .PUT("/api/review/settings", { body: { new_cards_per_session: chosen } })
          .then(({ error }) => (error ? { error } : { data: true })),
      );
      if (refusal) return refusal;
    }
    await onBegin("learn", chosen);
  });

  return (
    // Le navigateur refuse lui-même un nombre vide ou hors limites.
    <form onSubmit={onSubmit} className="flex flex-col items-start gap-4">
      <p>
        <span className="font-semibold">{t("learnCounts", { fresh, fragile })}</span>
        <br />
        {t("learnOrder")}
      </p>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
      <TextField
        ref={size}
        name="size"
        type="number"
        label={t("howMany")}
        min={1}
        max={MAX_SIZE}
        required
        defaultValue={review.new_cards_per_session}
      />
      <Button type="submit">{t("learn")}</Button>
    </form>
  );
}
