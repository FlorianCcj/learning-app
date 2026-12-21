"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { ConfirmButton } from "@/components/ui/confirm";
import { Menu } from "@/components/ui/menu";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";

export function DeckActions({ deckId, cardCount }: { deckId: string; cardCount: number }) {
  const t = useTranslations("DeckActions");
  const router = useRouter();

  return (
    <Menu title={t("title")}>
      <ConfirmButton
        label={t("delete")}
        onConfirm={async () => {
          const refusal = await refused(
            browserApi.DELETE("/api/decks/{deck_id}", { params: { path: { deck_id: deckId } } }),
          );
          if (refusal) return refusal;
          router.replace("/decks");
          router.refresh();
        }}
      >
        {t("deleteWarning", { count: cardCount })}
      </ConfirmButton>
    </Menu>
  );
}
