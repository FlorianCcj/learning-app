"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { ChoiceField } from "@/components/ui/field";
import { Menu } from "@/components/ui/menu";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, refused } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useAction } from "@/lib/use-send";

type Consequences = components["schemas"]["ConsequencesAnswer"];

export function DeckActions({ deckId }: { deckId: string }) {
  const t = useTranslations("DeckActions");
  const errors = useTranslations("Errors");
  const [known, setKnown] = useState<Consequences>();
  const { run: ask, refusal } = useAction(async () => {
    const { data, refusal } = await attempt(
      browserApi.GET("/api/decks/{deck_id}/deletion", {
        params: { path: { deck_id: deckId } },
      }),
    );
    setKnown(data);
    return refusal;
  });

  return (
    <Menu title={t("title")}>
      <Button variant="danger" onClick={ask}>
        {t("delete")}
      </Button>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
      {known && (
        <DeleteDialog deckId={deckId} known={known} onClose={() => setKnown(undefined)} />
      )}
    </Menu>
  );
}

type DialogProps = { deckId: string; known: Consequences; onClose: () => void };

/** Deux suppressions : laisser aux autres le temps de copier, ou tout retirer (D-56). */
function DeleteDialog({ deckId, known, onClose }: DialogProps) {
  const t = useTranslations("DeckActions");
  const common = useTranslations("Confirm");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const [when, setWhen] = useState<"later" | "now">("later");
  const params = { path: { deck_id: deckId } };
  const { run: remove, refusal } = useAction(async () => {
    const refusal = await refused(
      when === "now"
        ? browserApi.DELETE("/api/decks/{deck_id}", { params })
        : browserApi.PUT("/api/decks/{deck_id}/deletion", { params }),
    );
    if (refusal) return refusal;
    router.replace("/decks");
    router.refresh();
  });
  const alone = known.persons === 0;

  return (
    <Dialog title={t("question")} onClose={onClose}>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
      <p>
        {[
          t("content", { count: known.card_count }),
          ...Object.entries(known.contributors).map(([name, count]) =>
            t("contributor", { count, name: `@${name}` }),
          ),
        ].join(", ")}
      </p>
      {!alone && <p>{t("persons", { count: known.persons })}</p>}
      <ChoiceField
        label={t("when")}
        value={when}
        onChange={setWhen}
        options={[
          { value: "later", label: t("later", { days: known.days }) },
          { value: "now", label: t("now") },
        ]}
      />
      <p role="status">
        {when === "later" ? t("aboutLater") : alone ? t("nowAlone") : t("aboutNow")}
      </p>
      <div className="flex flex-wrap gap-3">
        <Button variant="danger" onClick={remove}>
          {t("delete")}
        </Button>
        <Button variant="ghost" onClick={onClose}>
          {common("cancel")}
        </Button>
      </div>
    </Dialog>
  );
}
