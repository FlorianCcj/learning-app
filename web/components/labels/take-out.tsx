"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import { useAction } from "@/lib/use-send";

type Props = {
  labelId: string;
  item: { deckId: string } | { cardId: string };
  /** Pour le lecteur d'écran : ce qui sort. */
  name: string;
  /** Une étiquette : seul mon tri change. */
  tag: boolean;
};

/** Sortir un deck ou une carte d'un dossier ou d'une étiquette. */
export function TakeOut({ labelId, item, name, tag }: Props) {
  const t = useTranslations("Folders");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const { run, refusal } = useAction(async () => {
    const label_id = labelId;
    const refusal = await refused(
      "deckId" in item
        ? browserApi.DELETE("/api/labels/{label_id}/decks/{deck_id}", {
            params: { path: { label_id, deck_id: item.deckId } },
          })
        : browserApi.DELETE("/api/labels/{label_id}/cards/{card_id}", {
            params: { path: { label_id, card_id: item.cardId } },
          }),
    );
    if (!refusal) router.refresh();
    return refusal;
  });
  return (
    <>
      <Button
        variant="ghost"
        onClick={run}
        aria-label={t(tag ? "takeOffNamed" : "takeOutNamed", { name })}
      >
        {tag ? t("takeOff") : t("takeOut")}
      </Button>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
    </>
  );
}
