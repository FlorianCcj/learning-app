"use client";

import { useLocale, useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { LOCALES, localeCookie } from "@/i18n/locale";

export function LanguagePicker() {
  const t = useTranslations("Language");
  const router = useRouter();

  return (
    <label className="flex items-center gap-2 text-sm">
      <span className="text-muted">{t("label")}</span>
      <select
        className="field w-auto py-1.5"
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
      </select>
    </label>
  );
}
