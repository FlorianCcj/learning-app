"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { CardEditor } from "@/components/cards/card-editor";
import { Button } from "@/components/ui/button";
import { browserApi } from "@/lib/api/browser";
import { attempt } from "@/lib/api/refusal";

const CONTINUE = "continue";

export function CardForm({ deckId, cardCount }: { deckId: string; cardCount: number }) {
  const t = useTranslations("NewCard");
  const decks = useTranslations("Decks");
  const router = useRouter();
  const [added, setAdded] = useState(0);

  return (
    <CardEditor
      onSave={async (draft, action) => {
        const { refusal } = await attempt(
          browserApi.POST("/api/decks/{deck_id}/cards", {
            params: { path: { deck_id: deckId } },
            body: draft,
          }),
        );
        if (refusal) return refusal;
        if (action === CONTINUE) {
          setAdded((count) => count + 1);
          return "next";
        }
        router.push(`/decks/${deckId}`);
      }}
    >
      <div className="flex flex-wrap gap-3">
        <Button type="submit" value={CONTINUE}>
          {t("addAndContinue")}
        </Button>
        <Button type="submit" variant="secondary">
          {t("add")}
        </Button>
      </div>
      {/* Toujours présent : un lecteur d'écran n'annonce que ce qui change. */}
      <p role="status">
        {added > 0 && t("added", { total: decks("count", { count: cardCount + added }) })}
      </p>
    </CardEditor>
  );
}
