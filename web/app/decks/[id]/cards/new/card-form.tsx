"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { TextAreaField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, fieldOf } from "@/lib/api/refusal";
import { useSend } from "@/lib/use-send";

const CONTINUE = "continue";

export function CardForm({ deckId, cardCount }: { deckId: string; cardCount: number }) {
  const t = useTranslations("NewCard");
  const decks = useTranslations("Decks");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const front = useRef<HTMLTextAreaElement>(null);
  const back = useRef<HTMLTextAreaElement>(null);
  const [added, setAdded] = useState(0);

  const { onSubmit, refusal } = useSend(async (event) => {
    const form = event.currentTarget;
    const submitter = event.nativeEvent.submitter as HTMLButtonElement | null;
    const { refusal } = await attempt(
      browserApi.POST("/api/decks/{deck_id}/cards", {
        params: { path: { deck_id: deckId } },
        body: { front: front.current?.value ?? "", back: back.current?.value ?? "" },
      }),
    );
    if (refusal) {
      (fieldOf(refusal, ["back"]) ? back : front).current?.focus();
      return refusal;
    }
    if (submitter?.value === CONTINUE) {
      setAdded((count) => count + 1);
      form.reset();
      front.current?.focus();
    } else {
      router.push(`/decks/${deckId}`);
    }
  });
  const field = fieldOf(refusal, ["front", "back"]);
  const error = refusal && errors(refusal.code, { limit: refusal.limit });

  return (
    <form onSubmit={onSubmit} noValidate className="flex flex-col gap-5">
      {error && !field && <Message kind="error">{error}</Message>}
      <TextAreaField
        ref={front}
        name="front"
        label={t("front")}
        error={field === "front" && error}
        autoFocus
      />
      <TextAreaField ref={back} name="back" label={t("back")} error={field === "back" && error} />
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
    </form>
  );
}
