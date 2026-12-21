"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import { useAction } from "@/lib/use-send";

/** Un deck partagé n'entre dans mes révisions que si je l'y ajoute (D-50). */
export function ReviewChoice({ deckId, inReview }: { deckId: string; inReview: boolean }) {
  const t = useTranslations("Deck");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const { run, refusal } = useAction(async () => {
    const params = { path: { deck_id: deckId } };
    const refusal = await refused(
      inReview
        ? browserApi.DELETE("/api/decks/{deck_id}/review", { params })
        : browserApi.PUT("/api/decks/{deck_id}/review", { params }),
    );
    if (!refusal) router.refresh();
    return refusal;
  });

  return (
    <div className="flex flex-wrap items-center gap-3">
      {!inReview && <span>{t("notInReview")}</span>}
      <Button variant={inReview ? "ghost" : "primary"} onClick={run}>
        {inReview ? t("removeFromReview") : t("addToReview")}
      </Button>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
    </div>
  );
}
