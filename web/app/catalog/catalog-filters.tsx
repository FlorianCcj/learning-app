"use client";

import { useLocale, useTranslations } from "next-intl";
import { usePathname, useRouter } from "next/navigation";
import { PublicTagsField } from "@/components/catalog/public-tags-field";
import { Button } from "@/components/ui/button";
import { SelectField, TextField } from "@/components/ui/field";
import { LANGUAGES } from "@/components/catalog/languages";

type Values = { text: string; tags: string; language: string };

export function CatalogFilters({ values }: { values: Values }) {
  const t = useTranslations("Catalog");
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
      <TextField name="text" label={t("text")} defaultValue={values.text} />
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
