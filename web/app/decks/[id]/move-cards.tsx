"use client";

import { useTranslations } from "next-intl";
import { useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { SelectField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import type { Refusal } from "@/lib/api/refusal";
import { useSend } from "@/lib/use-send";

type Props = {
  /** Ceux que je gère, sauf celui où sont les cartes. */
  decks: { id: string; name: string }[];
  onMove: (deckId: string) => Promise<Refusal | undefined>;
};

export function MoveCards(props: Props) {
  const t = useTranslations("CardList");
  const [open, setOpen] = useState(false);
  return (
    <>
      <Button variant="secondary" onClick={() => setOpen(true)}>
        {t("move")}
      </Button>
      {open && <MoveDialog {...props} onClose={() => setOpen(false)} />}
    </>
  );
}

function MoveDialog({ decks, onMove, onClose }: Props & { onClose: () => void }) {
  const t = useTranslations("MoveCards");
  const common = useTranslations("Confirm");
  const errors = useTranslations("Errors");
  const deck = useRef<HTMLSelectElement>(null);
  const { onSubmit, refusal } = useSend(async () => {
    const refusal = await onMove(deck.current?.value ?? "");
    if (!refusal) onClose();
    return refusal;
  });

  return (
    <Dialog title={t("title")} onClose={onClose}>
      <form onSubmit={onSubmit} noValidate className="flex flex-col gap-5">
        {refusal && (
          <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
        )}
        {decks.length > 0 ? (
          <SelectField ref={deck} label={t("deck")} hint={t("progress")}>
            {decks.map(({ id, name }) => (
              <option key={id} value={id}>
                {name}
              </option>
            ))}
          </SelectField>
        ) : (
          <p>{t("none")}</p>
        )}
        <div className="flex flex-wrap gap-3">
          {decks.length > 0 && <Button type="submit">{t("move")}</Button>}
          <Button variant="ghost" onClick={onClose}>
            {common("cancel")}
          </Button>
        </div>
      </form>
    </Dialog>
  );
}
