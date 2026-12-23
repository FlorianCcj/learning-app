"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useId, useRef, useState, type SubmitEvent } from "react";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { SelectField, TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import { useAction } from "@/lib/use-send";
import type { RightName, Target } from "./types";
import { useErrorText } from "@/lib/use-error-text";

/** Au-dessus du mien, un droit se voit sans pouvoir se choisir (D-62). */
const RIGHTS: RightName[] = ["read", "edit", "manage", "own"];

type Props = {
  target: Target;
  giveable: RightName[];
  /** Les personnes à qui j'ai déjà donné quelque chose. Il n'y a pas d'annuaire (D-63). */
  known: string[];
  /** Un dossier : ce qu'il ouvre se confirme avant (D-68). */
  confirm?: { items: number };
  /** L'instance prouve les adresses : on peut aussi en donner une (D-163). */
  byAddress: boolean;
};

export function ShareForm({ target, giveable, known, confirm, byAddress }: Props) {
  const t = useTranslations("Access");
  const errorText = useErrorText();
  const router = useRouter();
  const to = useRef<HTMLInputElement>(null);
  const suggestions = useId();
  const [right, setRight] = useState<RightName>("read");
  const [done, setDone] = useState<string>();
  const [asking, setAsking] = useState(false);
  const folders = useTranslations("Folders");
  const common = useTranslations("Confirm");

  const { run: send, refusal } = useAction(async () => {
    setAsking(false);
    const typed = to.current?.value.trim() ?? "";
    setDone(undefined);
    const refusal = await refused(
      browserApi.POST("/api/accesses/{kind}/{target_id}", {
        params: { path: { kind: target.kind, target_id: target.id } },
        body: { to: typed, right },
      }),
    );
    to.current?.focus();
    if (refusal) return refusal;
    setDone(typed.replace(/^@/, ""));
    if (to.current) to.current.value = "";
    router.refresh();
  });

  function onSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    if (confirm) setAsking(true);
    else void send();
  }

  return (
    <form onSubmit={onSubmit} noValidate className="flex flex-col gap-5">
      <TextField
        ref={to}
        label={t(byAddress ? "to" : "toPseudonym")}
        hint={t("aboutTo")}
        error={refusal && errorText(refusal)}
        list={suggestions}
        maxLength={254}
        autoComplete="off"
        autoCapitalize="none"
        spellCheck={false}
      />
      <datalist id={suggestions}>
        {known.map((name) => (
          <option key={name} value={`@${name}`} />
        ))}
      </datalist>
      <SelectField
        label={t("right")}
        hint={right !== "create" && t(`explained.${right}`)}
        value={right}
        onChange={({ target }) => setRight(target.value as RightName)}
      >
        {RIGHTS.map((name) => (
          <option key={name} value={name} disabled={!giveable.includes(name)}>
            {giveable.includes(name)
              ? t(`rights.${name}`)
              : t("tooHigh", { right: t(`rights.${name}`) })}
          </option>
        ))}
      </SelectField>
      <div>
        <Button type="submit">{t("share")}</Button>
      </div>
      {asking && confirm && (
        <Dialog title={t("share")} onClose={() => setAsking(false)}>
          <p>
            {folders("confirmShare", { items: confirm.items, right: t(`rights.${right}`) })}
          </p>
          <div className="flex flex-wrap gap-3">
            <Button onClick={send}>{t("share")}</Button>
            <Button variant="ghost" onClick={() => setAsking(false)}>
              {common("cancel")}
            </Button>
          </div>
        </Dialog>
      )}
      {/* Le même message avec ou sans compte : rien ne dit qui est inscrit (D-62). */}
      {done && (
        <Message>{done.includes("@") ? t("shared") : t("sharedWith", { name: done })}</Message>
      )}
    </form>
  );
}
