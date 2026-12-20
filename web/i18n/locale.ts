// Langue de l'interface (D-86, D-87) : le choix de la personne, sinon la langue du navigateur.

export const LOCALES = ["fr", "en"] as const;
export type Locale = (typeof LOCALES)[number];

export const LOCALE_COOKIE = "locale";
const LOCALE_COOKIE_SECONDS = 365 * 24 * 3600;

const isLocale = (value: string | undefined): value is Locale =>
  LOCALES.some((locale) => locale === value);

/** Langue préférée d'un en-tête Accept-Language, sans sa région : « fr-CH, en;q=0.8 » → « fr ». */
function preferredLanguage(acceptLanguage: string): string {
  const languages = acceptLanguage.split(",").map((part) => {
    const [tag, ...parameters] = part.trim().toLowerCase().split(";");
    const weight = parameters.find((parameter) => parameter.trim().startsWith("q="));
    return { tag, weight: weight ? Number(weight.trim().slice(2)) || 0 : 1 };
  });
  languages.sort((a, b) => b.weight - a.weight); // tri stable : l'ordre départage
  return languages[0].tag.split("-")[0];
}

/** Français si le navigateur est en français, quelle que soit la région ; anglais sinon. */
export function chooseLocale(chosen: string | undefined, acceptLanguage: string | null): Locale {
  if (isLocale(chosen)) return chosen;
  return preferredLanguage(acceptLanguage ?? "") === "fr" ? "fr" : "en";
}

/** Choix gardé sur l'appareil. Il ira aussi sur le compte quand les comptes existeront (D-86). */
export const localeCookie = (locale: Locale) =>
  `${LOCALE_COOKIE}=${locale}; path=/; max-age=${LOCALE_COOKIE_SECONDS}; samesite=lax`;
