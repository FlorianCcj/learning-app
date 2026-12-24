"use client";

import { useLocale, useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { ChoiceField } from "@/components/ui/field";
import { LOCALES, localeCookie, type Locale } from "@/i18n/locale";

export function LanguagePicker() {
  const t = useTranslations("Language");
  const router = useRouter();
  // Le bouton répond tout de suite ; les textes suivent quand la page est recalculée.
  const [chosen, setChosen] = useState<Locale>(useLocale());

  return (
    <ChoiceField
      label={t("label")}
      options={LOCALES.map((value) => ({
        value,
        label: <span lang={value}>{t(`names.${value}`)}</span>,
      }))}
      value={chosen}
      onChange={(locale) => {
        setChosen(locale);
        document.cookie = localeCookie(locale);
        router.refresh();
      }}
    />
  );
}
