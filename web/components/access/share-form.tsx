"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useId, useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { SelectField, TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import { useSend } from "@/lib/use-send";
import type { RightName, Target } from "./types";

/** Au-dessus du mien, un droit se voit sans pouvoir se choisir (D-62). */
const RIGHTS: RightName[] = ["read", "edit", "manage", "own"];

type Props = {
  target: Target;
  giveable: RightName[];
  /** Les personnes à qui j'ai déjà donné quelque chose. Il n'y a pas d'annuaire (D-63). */
  known: string[];
};

export function ShareForm({ target, giveable, known }: Props) {
  const t = useTranslations("Access");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const to = useRef<HTMLInputElement>(null);
  const suggestions = useId();
  const [right, setRight] = useState<RightName>("read");
  const [done, setDone] = useState<string>();

  const { onSubmit, refusal } = useSend(async () => {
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

  return (
    <form onSubmit={onSubmit} noValidate className="flex flex-col gap-5">
      <TextField
        ref={to}
        label={t("to")}
        hint={t("aboutTo")}
        error={refusal && errors(refusal.code, { limit: refusal.limit })}
        list={suggestions}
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
      {/* Le même message avec ou sans compte : rien ne dit qui est inscrit (D-62). */}
      {done && (
        <Message>{done.includes("@") ? t("shared") : t("sharedWith", { name: done })}</Message>
      )}
    </form>
  );
}
