"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { EditCard } from "@/app/decks/[id]/edit-card";
import { Button } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import { useAction } from "@/lib/use-send";

/** Corriger la carte, ou la laisser telle quelle. Dans les deux cas, l'auteur est prévenu. */
export function CloseError({ errorId, cardId }: { errorId: string; cardId: string }) {
  const t = useTranslations("CardError");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const { run: close, refusal } = useAction(async (fixed: boolean) => {
    const refusal = await refused(
      browserApi.POST("/api/card-errors/{error_id}/close", {
        params: { path: { error_id: errorId } },
        body: { fixed },
      }),
    );
    if (!refusal) router.refresh();
    return refusal;
  });

  return (
    <div className="flex flex-wrap gap-3">
      <EditCard cardId={cardId} onSaved={() => void close(true)} />
      <Button variant="ghost" onClick={() => close(false)}>
        {t("close")}
      </Button>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
    </div>
  );
}
