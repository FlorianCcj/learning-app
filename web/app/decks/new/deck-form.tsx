"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useRef } from "react";
import { Button, ButtonLink } from "@/components/ui/button";
import { TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, fieldOf } from "@/lib/api/refusal";
import { useSend } from "@/lib/use-send";
import { useErrorText } from "@/lib/use-error-text";

export function DeckForm() {
  const t = useTranslations("NewDeck");
  const errorText = useErrorText();
  const router = useRouter();
  const name = useRef<HTMLInputElement>(null);

  const { onSubmit, refusal } = useSend(async () => {
    const { data, refusal } = await attempt(
      browserApi.POST("/api/decks", { body: { name: name.current?.value ?? "" } }),
    );
    if (refusal) {
      name.current?.focus();
      return refusal;
    }
    // Droit à la première carte (D-49). `replace` : revenir en arrière ne recrée pas le deck.
    router.replace(`/decks/${data.id}/cards/new`);
  });
  const field = fieldOf(refusal, ["name"]);
  const error = refusal && errorText(refusal);

  return (
    <form onSubmit={onSubmit} noValidate className="flex flex-col gap-5">
      {error && !field && <Message kind="error">{error}</Message>}
      <TextField
        ref={name}
        name="name"
        label={t("name")}
        hint={t("private")}
        error={field && error}
        autoComplete="off"
        autoFocus
      />
      <div className="flex flex-wrap gap-3">
        <Button type="submit">{t("create")}</Button>
        <ButtonLink href="/decks" variant="ghost">
          {t("cancel")}
        </ButtonLink>
      </div>
    </form>
  );
}
