"use client";

import { useLocale, useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { SelectField } from "@/components/ui/field";
import { LOCALES, localeCookie } from "@/i18n/locale";

export function LanguagePicker() {
  const t = useTranslations("Language");
  const router = useRouter();

  return (
    <SelectField
      inline
      label={t("label")}
      value={useLocale()}
      onChange={(e) => {
        const locale = LOCALES.find((known) => known === e.target.value);
        if (!locale) return;
        document.cookie = localeCookie(locale);
        router.refresh();
      }}
    >
      {LOCALES.map((locale) => (
        <option key={locale} value={locale} lang={locale}>
          {t(`names.${locale}`)}
        </option>
      ))}
    </SelectField>
  );
}
