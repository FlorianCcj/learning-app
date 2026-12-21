"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import { useAction } from "@/lib/use-send";

export function CancelDeletion({ deckId }: { deckId: string }) {
  const t = useTranslations("Trash");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const { run, refusal } = useAction(async () => {
    const refusal = await refused(
      browserApi.DELETE("/api/decks/{deck_id}/deletion", {
        params: { path: { deck_id: deckId } },
      }),
    );
    if (!refusal) router.refresh();
    return refusal;
  });
  return (
    <>
      <Button variant="secondary" onClick={run}>
        {t("cancel")}
      </Button>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
    </>
  );
}
