"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { ConfirmButton } from "@/components/ui/confirm";
import { browserApi } from "@/lib/api/browser";
import { attempt } from "@/lib/api/refusal";

/** Un deck à soi, avec les mêmes cartes (D-04). */
export function CopyDeck({ deckId }: { deckId: string }) {
  const t = useTranslations("Copy");
  const router = useRouter();

  async function copy() {
    const { data, refusal } = await attempt(
      browserApi.POST("/api/decks/{deck_id}/copy", { params: { path: { deck_id: deckId } } }),
    );
    if (refusal) return refusal;
    router.push(`/decks/${data.id}`);
    router.refresh();
  }

  return (
    <ConfirmButton label={t("deck")} variant="secondary" onConfirm={copy}>
      {t("deckWarning")}
    </ConfirmButton>
  );
}
