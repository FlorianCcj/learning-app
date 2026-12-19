// Apparence de l'app (D-48) : un style parmi trois, et un mode clair / sombre / système.
// Les choix vivent dans localStorage et se posent sur <html> en data-style,
// data-mode (choix) et data-theme (mode résolu, lu par themes.css).

export const STYLES = [
  { id: "fiche", label: "Fiche" },
  { id: "cahier", label: "Cahier" },
  { id: "jeu", label: "Jeu" },
] as const;

export const MODES = [
  { id: "system", label: "Système" },
  { id: "light", label: "Clair" },
  { id: "dark", label: "Sombre" },
] as const;

export type StyleId = (typeof STYLES)[number]["id"];
export type ModeId = (typeof MODES)[number]["id"];

// Valeurs codées en dur : un paramètre de config n'apporterait rien ici.
export const DEFAULT_STYLE: StyleId = "fiche";
export const DEFAULT_MODE: ModeId = "system";

export type AppearanceConfig = {
  keys: { style: string; mode: string };
  styles: string[];
  modes: string[];
  defaults: { style: string; mode: string };
};

export const APPEARANCE: AppearanceConfig = {
  keys: { style: "ui-style", mode: "ui-mode" },
  styles: STYLES.map((s) => s.id),
  modes: MODES.map((m) => m.id),
  defaults: { style: DEFAULT_STYLE, mode: DEFAULT_MODE },
};

// Lit les choix enregistrés et les pose sur <html>.
// Autonome (aucune référence extérieure) : elle est aussi sérialisée telle quelle
// dans le script en ligne de <head>, qui s'exécute avant le premier affichage.
export function applyAppearance(cfg: AppearanceConfig): void {
  function read(key: string, allowed: string[], fallback: string): string {
    try {
      const value = localStorage.getItem(key);
      return value !== null && allowed.indexOf(value) >= 0 ? value : fallback;
    } catch {
      return fallback;
    }
  }
  const style = read(cfg.keys.style, cfg.styles, cfg.defaults.style);
  const mode = read(cfg.keys.mode, cfg.modes, cfg.defaults.mode);
  const dark =
    mode === "dark" ||
    (mode === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches);
  const root = document.documentElement;
  root.dataset.style = style;
  root.dataset.mode = mode;
  root.dataset.theme = dark ? "dark" : "light";
}

// Script en ligne : applique les choix, puis suit le thème du système en mode Système.
export const appearanceScript = `(function(){var a=${applyAppearance.toString()},c=${JSON.stringify(
  APPEARANCE,
)};a(c);window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change",function(){a(c)})})()`;
