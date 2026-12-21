"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import { SelectField } from "@/components/ui/field";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import { useSend } from "@/lib/use-send";
import type { RightName, Target } from "./types";

type Props = {
  target: Target;
  giveable: RightName[];
  /** Les groupes dont je suis responsable : en être membre ne suffit pas (D-68). */
  groups: { id: string; name: string; member_count: number }[];
};

/** Donner un droit aux membres d'un groupe, y compris à ceux qui entreront plus tard. */
export function GroupShareForm({ target, giveable, groups }: Props) {
  const t = useTranslations("Access");
  const g = useTranslations("Groups");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const choices = giveable.filter((right) => right !== "create");
  const [group, setGroup] = useState(groups[0]?.id ?? "");
  const [right, setRight] = useState<RightName>(choices[0] ?? "read");
  const [done, setDone] = useState<string>();
  const chosen = groups.find(({ id }) => id === group);

  const { onSubmit, refusal } = useSend(async () => {
    setDone(undefined);
    const refusal = await refused(
      browserApi.POST("/api/accesses/{kind}/{target_id}/groups", {
        params: { path: { kind: target.kind, target_id: target.id } },
        body: { group_id: group, right },
      }),
    );
    if (refusal) return refusal;
    setDone(chosen?.name);
    router.refresh();
  });

  return (
    <form onSubmit={onSubmit} noValidate className="flex flex-col items-start gap-3">
      <h2 className="text-xl">{t("withGroup")}</h2>
      <SelectField
        label={g("title")}
        value={group}
        onChange={({ target }) => setGroup(target.value)}
      >
        {groups.map(({ id, name }) => (
          <option key={id} value={id}>
            {name}
          </option>
        ))}
      </SelectField>
      {chosen && (
        <p className="text-sm text-muted">{g("members", { count: chosen.member_count })}</p>
      )}
      <SelectField
        label={t("right")}
        value={right}
        onChange={({ target }) => setRight(target.value as RightName)}
      >
        {choices.map((name) => (
          <option key={name} value={name}>
            {t(`rights.${name}`)}
          </option>
        ))}
      </SelectField>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
      {done && <Message>{t("sharedWithGroup", { name: done })}</Message>}
      <Button type="submit" variant="secondary" icon="group">
        {t("shareWithGroup")}
      </Button>
    </form>
  );
}
