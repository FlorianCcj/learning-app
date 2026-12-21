"use client";

import { useTranslations } from "next-intl";
import { usePathname, useRouter } from "next/navigation";
import { useRef } from "react";
import { Button } from "@/components/ui/button";
import { SelectField, TextField } from "@/components/ui/field";

type Values = { text: string; deck: string; added: string; below: string };

/** Les filtres vont dans l'adresse : on peut revenir à un même suivi. */
export function TrackingFilters({
  decks,
  values,
}: {
  decks: { id: string; name: string }[];
  values: Values;
}) {
  const t = useTranslations("Tracking");
  const router = useRouter();
  const pathname = usePathname();
  const form = useRef<HTMLFormElement>(null);

  function apply(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const query = new URLSearchParams();
    for (const [key, value] of data)
      if (typeof value === "string" && value.trim()) query.set(key, value.trim());
    router.replace(query.size ? `${pathname}?${query}` : pathname);
  }

  return (
    <form ref={form} onSubmit={apply} className="flex flex-col items-start gap-3" role="search">
      <TextField
        name="text"
        label={t("text")}
        hint={t("textHint")}
        defaultValue={values.text}
      />
      <SelectField name="deck" label={t("deck")} defaultValue={values.deck}>
        <option value="">{t("allDecks")}</option>
        {decks.map(({ id, name }) => (
          <option key={id} value={id}>
            {name}
          </option>
        ))}
      </SelectField>
      <SelectField name="added" label={t("addedFilter")} defaultValue={values.added}>
        <option value="">{t("any")}</option>
        <option value="yes">{t("added")}</option>
        <option value="no">{t("notAdded")}</option>
      </SelectField>
      <SelectField name="below" label={t("below")} defaultValue={values.below}>
        <option value="">{t("any")}</option>
        {[25, 50, 75, 100].map((percent) => (
          <option key={percent} value={percent}>
            {t("belowPercent", { percent })}
          </option>
        ))}
      </SelectField>
      <Button type="submit" variant="secondary">
        {t("filter")}
      </Button>
    </form>
  );
}
