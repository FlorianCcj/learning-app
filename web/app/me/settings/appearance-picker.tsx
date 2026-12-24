"use client";

import { useTranslations } from "next-intl";
import { useSyncExternalStore } from "react";
import { ChoiceField } from "@/components/ui/field";
import {
  APPEARANCE,
  DEFAULT_MODE,
  DEFAULT_STYLE,
  MODES,
  STYLES,
  applyAppearance,
  type ModeId,
  type StyleId,
} from "@/app/appearance";

// Le sélecteur lit l'état sur <html>, que le script en ligne a déjà posé.
function subscribe(onChange: () => void) {
  const observer = new MutationObserver(onChange);
  observer.observe(document.documentElement, {
    attributes: true,
    attributeFilter: ["data-style", "data-mode", "data-theme"],
  });
  return () => observer.disconnect();
}

// Le script n'y pose que des valeurs connues.
const readStyle = () => (document.documentElement.dataset.style ?? DEFAULT_STYLE) as StyleId;
const readMode = () => (document.documentElement.dataset.mode ?? DEFAULT_MODE) as ModeId;
const readTheme = () => document.documentElement.dataset.theme ?? "light";

function save(key: string, value: string) {
  try {
    localStorage.setItem(key, value);
  } catch {
    // Stockage indisponible (navigation privée stricte) : le choix vaut pour la page.
  }
  applyAppearance(APPEARANCE);
}

export function AppearancePicker() {
  const t = useTranslations("Appearance");

  const style = useSyncExternalStore(subscribe, readStyle, () => DEFAULT_STYLE);
  const mode = useSyncExternalStore(subscribe, readMode, () => DEFAULT_MODE);
  const theme = useSyncExternalStore(subscribe, readTheme, () => "light");

  return (
    <>
      <ChoiceField
        label={t("style")}
        options={STYLES.map((id) => ({
          value: id,
          label: <Sample style={id} theme={theme} />,
        }))}
        value={style}
        onChange={(chosen) => save(APPEARANCE.keys.style, chosen)}
      />
      <ChoiceField
        label={t("mode")}
        options={MODES.map((id) => ({ value: id, label: t(`modes.${id}`) }))}
        value={mode}
        onChange={(chosen) => save(APPEARANCE.keys.mode, chosen)}
      />
    </>
  );
}

/** Chaque style se montre sur une carte (D-78). */
function Sample({ style, theme }: { style: StyleId; theme: string }) {
  const t = useTranslations("Appearance");
  return (
    <span
      data-style={style}
      data-theme={theme}
      className="my-2 flex w-36 flex-col gap-2 rounded-card border border-border bg-background p-3 font-sans text-foreground"
    >
      <span aria-hidden="true" className="card paper p-3 text-center font-head">
        {t("sample")}
      </span>
      {t(`styles.${style}`)}
    </span>
  );
}
