"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { SelectField, TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, fieldOf } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useAction, useSend } from "@/lib/use-send";
import { useErrorText } from "@/lib/use-error-text";

type Deck = components["schemas"]["DeckAnswer"];
type Props = { cardId: string; started: boolean; onSaved?: () => void };

/** Une copie à soi, dans un de ses decks ou dans un nouveau (D-55). */
export function CopyCard(props: Props) {
  const t = useTranslations("Copy");
  const errorText = useErrorText();
  const [decks, setDecks] = useState<Deck[]>();
  const { run: open, refusal } = useAction(async () => {
    const { data, refusal } = await attempt(browserApi.GET("/api/decks"));
    setDecks(data?.filter((deck) => deck.right !== "read"));
    return refusal;
  });

  return (
    <>
      <Button variant="secondary" onClick={open}>
        {t("card")}
      </Button>
      {refusal && <Message kind="error">{errorText(refusal)}</Message>}
      {decks && <CopyDialog {...props} decks={decks} onClose={() => setDecks(undefined)} />}
    </>
  );
}

function CopyDialog({
  cardId,
  started,
  decks,
  onSaved,
  onClose,
}: Props & { decks: Deck[]; onClose: () => void }) {
  const t = useTranslations("Copy");
  const common = useTranslations("Confirm");
  const errorText = useErrorText();
  const router = useRouter();
  // Vide : un nouveau deck.
  const [into, setInto] = useState(decks[0]?.id ?? "");
  const name = useRef<HTMLInputElement>(null);

  const { onSubmit, refusal } = useSend(async () => {
    const { data, refusal } = await attempt(
      browserApi.POST("/api/cards/{card_id}/copy", {
        params: { path: { card_id: cardId } },
        body: into ? { deck_id: into } : { deck_name: name.current?.value ?? "" },
      }),
    );
    if (refusal) {
      name.current?.focus();
      return refusal;
    }
    onClose();
    onSaved?.();
    router.push(`/decks/${data.deck_id}`);
    router.refresh();
  });
  const nameError = fieldOf(refusal, ["name"]);
  const error = refusal && errorText(refusal);

  return (
    <Dialog title={t("card")} onClose={onClose}>
      <form onSubmit={onSubmit} noValidate className="flex flex-col gap-5">
        {error && !nameError && <Message kind="error">{error}</Message>}
        <SelectField
          label={t("into")}
          value={into}
          onChange={({ target }) => setInto(target.value)}
        >
          {decks.map((deck) => (
            <option key={deck.id} value={deck.id}>
              {deck.name}
            </option>
          ))}
          <option value="">{t("new")}</option>
        </SelectField>
        {!into && (
          <TextField
            ref={name}
            label={t("name")}
            error={nameError && error}
            autoComplete="off"
          />
        )}
        <p>{t("independent")}</p>
        {started && <Message kind="warning">{t("noProgress")}</Message>}
        <div className="flex flex-wrap gap-3">
          <Button type="submit">{t("copy")}</Button>
          <Button variant="ghost" onClick={onClose}>
            {common("cancel")}
          </Button>
        </div>
      </form>
    </Dialog>
  );
}
