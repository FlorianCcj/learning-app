"use client";

import { useTranslations } from "next-intl";
import { useLayoutEffect, useSyncExternalStore } from "react";
import {
  APPEARANCE,
  DEFAULT_MODE,
  DEFAULT_STYLE,
  MODES,
  STYLES,
  applyAppearance,
} from "./appearance";

// Le sélecteur lit l'état sur <html>, que le script en ligne a déjà posé.
function subscribe(onChange: () => void) {
  const observer = new MutationObserver(onChange);
  observer.observe(document.documentElement, {
    attributes: true,
    attributeFilter: ["data-style", "data-mode"],
  });
  return () => observer.disconnect();
}

const readStyle = () => document.documentElement.dataset.style ?? DEFAULT_STYLE;
const readMode = () => document.documentElement.dataset.mode ?? DEFAULT_MODE;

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

  // En dev, React remonte le document et efface les attributs posés par le script.
  useLayoutEffect(() => applyAppearance(APPEARANCE), []);

  const style = useSyncExternalStore(subscribe, readStyle, () => DEFAULT_STYLE);
  const mode = useSyncExternalStore(subscribe, readMode, () => DEFAULT_MODE);

  return (
    <div className="flex flex-wrap items-center gap-3 text-sm">
      <label className="flex items-center gap-2">
        <span className="text-muted">{t("style")}</span>
        <select
          className="field w-auto py-1.5"
          value={style}
          onChange={(e) => save(APPEARANCE.keys.style, e.target.value)}
        >
          {STYLES.map((id) => (
            <option key={id} value={id}>
              {t(`styles.${id}`)}
            </option>
          ))}
        </select>
      </label>
      <label className="flex items-center gap-2">
        <span className="text-muted">{t("mode")}</span>
        <select
          className="field w-auto py-1.5"
          value={mode}
          onChange={(e) => save(APPEARANCE.keys.mode, e.target.value)}
        >
          {MODES.map((id) => (
            <option key={id} value={id}>
              {t(`modes.${id}`)}
            </option>
          ))}
        </select>
      </label>
    </div>
  );
}
