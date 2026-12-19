"use client";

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
  // En dev, React remonte le document et efface les attributs posés par le script.
  useLayoutEffect(() => applyAppearance(APPEARANCE), []);

  const style = useSyncExternalStore(subscribe, readStyle, () => DEFAULT_STYLE);
  const mode = useSyncExternalStore(subscribe, readMode, () => DEFAULT_MODE);

  return (
    <div className="flex flex-wrap items-center gap-3 text-sm">
      <label className="flex items-center gap-2">
        <span className="text-muted">Style</span>
        <select
          className="field w-auto py-1.5"
          value={style}
          onChange={(e) => save(APPEARANCE.keys.style, e.target.value)}
        >
          {STYLES.map((s) => (
            <option key={s.id} value={s.id}>
              {s.label}
            </option>
          ))}
        </select>
      </label>
      <label className="flex items-center gap-2">
        <span className="text-muted">Mode</span>
        <select
          className="field w-auto py-1.5"
          value={mode}
          onChange={(e) => save(APPEARANCE.keys.mode, e.target.value)}
        >
          {MODES.map((m) => (
            <option key={m.id} value={m.id}>
              {m.label}
            </option>
          ))}
        </select>
      </label>
    </div>
  );
}
