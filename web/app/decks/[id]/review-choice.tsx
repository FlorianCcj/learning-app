"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import { useAction } from "@/lib/use-send";

type Props = { deckId?: string; labelId?: string; inReview: boolean };

/** Un deck partagé n'entre dans mes révisions que si je l'y ajoute (D-50), lui ou un dossier qui le
 * contient (D-94). Sans `deckId` ni `labelId` : les cartes partagées une à une. */
export function ReviewChoice({ deckId, labelId, inReview }: Props) {
  const t = useTranslations("Deck");
  const shared = useTranslations("SharedCards");
  const folders = useTranslations("Folders");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const { run, refusal } = useAction(async () => {
    const refusal = await refused(send(deckId, labelId, inReview ? "DELETE" : "PUT"));
    if (!refusal) router.refresh();
    return refusal;
  });

  return (
    <div className="flex flex-wrap items-center gap-3">
      {labelId ? (
        <span>{inReview ? folders("followed") : folders("notFollowed")}</span>
      ) : (
        !inReview && <span>{deckId ? t("notInReview") : shared("notInReview")}</span>
      )}
      <Button variant={inReview ? "ghost" : "primary"} onClick={run}>
        {inReview ? t("removeFromReview") : t("addToReview")}
      </Button>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
    </div>
  );
}

function send(
  deckId: string | undefined,
  labelId: string | undefined,
  method: "PUT" | "DELETE",
) {
  const add = method === "PUT";
  if (labelId) {
    const path = "/api/labels/{label_id}/review";
    const params = { path: { label_id: labelId } };
    return add ? browserApi.PUT(path, { params }) : browserApi.DELETE(path, { params });
  }
  if (!deckId) {
    const path = "/api/shared-cards/review";
    return add ? browserApi.PUT(path) : browserApi.DELETE(path);
  }
  const path = "/api/decks/{deck_id}/review";
  const params = { path: { deck_id: deckId } };
  return add ? browserApi.PUT(path, { params }) : browserApi.DELETE(path, { params });
}
