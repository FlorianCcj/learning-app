"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { CardEditor } from "@/components/cards/card-editor";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { ChoiceField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, refused } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useAction } from "@/lib/use-send";

type CardToEdit = components["schemas"]["CardToEditAnswer"];

/** Modifier une carte dans une fenêtre, et dire si son sens change (D-51, D-104). */
export function EditCard({ cardId, onSaved }: { cardId: string; onSaved?: () => void }) {
  const t = useTranslations("EditCard");
  const errors = useTranslations("Errors");
  const [card, setCard] = useState<CardToEdit>();
  const { run: open, refusal } = useAction(async () => {
    const { data, refusal } = await attempt(
      browserApi.GET("/api/cards/{card_id}", { params: { path: { card_id: cardId } } }),
    );
    setCard(data);
    return refusal;
  });

  return (
    <>
      <Button variant="secondary" onClick={open}>
        {t("edit")}
      </Button>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
      {card && <EditDialog card={card} onSaved={onSaved} onClose={() => setCard(undefined)} />}
    </>
  );
}

type DialogProps = { card: CardToEdit; onSaved?: () => void; onClose: () => void };

function EditDialog({ card, onSaved, onClose }: DialogProps) {
  const t = useTranslations("EditCard");
  const router = useRouter();
  const [change, setChange] = useState<"meaning" | "minor">("meaning");
  const [newKind, setNewKind] = useState(false);
  const startsOver = newKind || change === "meaning";

  return (
    <Dialog title={t("title")} onClose={onClose}>
      <CardEditor
        initial={card}
        onKind={(kind) => setNewKind(kind !== card.kind)}
        aboutKind={newKind && <Message>{t("newKind")}</Message>}
        onSave={async (draft) => {
          const refusal = await refused(
            browserApi.PUT("/api/cards/{card_id}", {
              params: { path: { card_id: card.id } },
              body: { ...draft, new_meaning: startsOver, version: card.version },
            }),
          );
          if (refusal) return refusal;
          onClose();
          onSaved?.();
          router.refresh();
        }}
      >
        {!newKind && (
          <ChoiceField
            label={t("change")}
            options={[
              { value: "meaning", label: t("meaning") },
              { value: "minor", label: t("minor") },
            ]}
            value={change}
            onChange={setChange}
          />
        )}
        <p role="status">
          {startsOver ? t("startOver", { count: card.reviewers }) : t("keep")}
        </p>
        <div className="flex flex-wrap gap-3">
          <Button type="submit">{t("save")}</Button>
          <Button variant="ghost" onClick={onClose}>
            {t("cancel")}
          </Button>
        </div>
      </CardEditor>
    </Dialog>
  );
}
