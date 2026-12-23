"use client";

import { useLocale, useTranslations } from "next-intl";
import { usePathname, useRouter } from "next/navigation";
import { PublicTagsField } from "@/components/catalog/public-tags-field";
import { Button } from "@/components/ui/button";
import { SelectField, TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { LANGUAGES } from "@/components/catalog/languages";
import type { Refusal } from "@/lib/api/refusal";
import { useErrorText } from "@/lib/use-error-text";

type Values = { text: string; tags: string; language: string };

/** Longueur du texte cherché : `text`, dans routes/catalog.py. */
const TEXT_MAX_CHARS = 100;

export function CatalogFilters({ values, refusal }: { values: Values; refusal?: Refusal }) {
  const t = useTranslations("Catalog");
  const errorText = useErrorText();
  const locale = useLocale();
  const router = useRouter();
  const pathname = usePathname();
  const names = new Intl.DisplayNames([locale], { type: "language" });

  function apply(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const query = new URLSearchParams();
    for (const [key, value] of new FormData(event.currentTarget)) {
      if (typeof value === "string" && value.trim()) query.set(key, value.trim());
    }
    router.replace(query.size ? `${pathname}?${query}` : pathname);
  }

  return (
    <form onSubmit={apply} role="search" className="flex flex-col items-start gap-3">
      {refusal && <Message kind="error">{errorText(refusal)}</Message>}
      <TextField
        name="text"
        label={t("text")}
        maxLength={TEXT_MAX_CHARS}
        defaultValue={values.text}
      />
      <PublicTagsField
        name="tags"
        label={t("publicTags")}
        hint={t("publicTagsHint")}
        defaultValue={values.tags}
      />
      <SelectField name="language" label={t("language")} defaultValue={values.language}>
        <option value="">{t("anyLanguage")}</option>
        {LANGUAGES.map((code) => (
          <option key={code} value={code}>
            {names.of(code)}
          </option>
        ))}
      </SelectField>
      <Button type="submit" variant="secondary">
        {t("search")}
      </Button>
    </form>
  );
}
