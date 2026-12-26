"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { CheckboxField, TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused, type Refusal } from "@/lib/api/refusal";
import { splitNames } from "@/lib/names";
import { useSend } from "@/lib/use-send";
import { useErrorText } from "@/lib/use-error-text";

type Save = (names: string[]) => Promise<Refusal | undefined>;
type Props = {
  /** `save` : pour plusieurs cartes, dont on ne fait qu'ajouter des étiquettes. */
  target: { deckId: string } | { cardId: string } | { save: Save };
  /** Celles que porte l'objet. */
  current: string[];
  /** Toutes les miennes. */
  mine: string[];
  onSaved?: () => void;
};

/** Poser et retirer mes étiquettes sur un deck ou une carte. */
export function LabelEditor(props: Props) {
  const t = useTranslations("Labels");
  const [open, setOpen] = useState(false);
  return (
    <>
      <Button variant="secondary" icon="tag" onClick={() => setOpen(true)}>
        {t("edit")}
      </Button>
      {open && <LabelDialog {...props} onClose={() => setOpen(false)} />}
    </>
  );
}

async function save(target: Props["target"], names: string[]) {
  if ("save" in target) return target.save(names);
  return refused(
    "deckId" in target
      ? browserApi.PUT("/api/decks/{deck_id}/labels", {
          params: { path: { deck_id: target.deckId } },
          body: { names },
        })
      : browserApi.PUT("/api/cards/{card_id}/labels", {
          params: { path: { card_id: target.cardId } },
          body: { names },
        }),
  );
}

function LabelDialog({ target, current, mine, onSaved, onClose }: Props & { onClose: () => void }) {
  const t = useTranslations("Labels");
  const errorText = useErrorText();
  const router = useRouter();
  const [kept, setKept] = useState(() => new Set(current));
  const added = useRef<HTMLInputElement>(null);

  const { onSubmit, refusal } = useSend(async () => {
    const refusal = await save(target, [...kept, ...splitNames(added.current?.value ?? "")]);
    if (refusal) return refusal;
    onClose();
    onSaved?.();
    router.refresh();
  });

  return (
    <Dialog title={t("title")} onClose={onClose}>
      <form onSubmit={onSubmit} noValidate className="flex flex-col gap-5">
        <p>{t("mineOnly")}</p>
        <p className="text-sm text-muted">{t("folderHint")}</p>
        {refusal && <Message kind="error">{errorText(refusal)}</Message>}
        {mine.length > 0 && (
          <ul>
            {mine.map((name) => (
              <li key={name} className="wrap-anywhere">
                <CheckboxField
                  label={name}
                  checked={kept.has(name)}
                  onChange={({ target }) => {
                    const next = new Set(kept);
                    if (target.checked) next.add(name);
                    else next.delete(name);
                    setKept(next);
                  }}
                />
              </li>
            ))}
          </ul>
        )}
        <TextField ref={added} label={t("new")} hint={t("commas")} autoComplete="off" />
        <div className="flex flex-wrap gap-3">
          <Button type="submit">{t("save")}</Button>
          <Button variant="ghost" onClick={onClose}>
            {t("cancel")}
          </Button>
        </div>
      </form>
    </Dialog>
  );
}
