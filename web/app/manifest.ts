import type { MetadataRoute } from "next";
import { getLocale, getTranslations } from "next-intl/server";

/** Installer l'app sur l'écran d'accueil (CA-99). Couleurs du style Fiche. */
export default async function manifest(): Promise<MetadataRoute.Manifest> {
  const t = await getTranslations("App");
  return {
    id: "/",
    start_url: "/",
    name: t("name"),
    short_name: t("name"),
    description: t("description"),
    lang: await getLocale(),
    display: "standalone",
    background_color: "#fbf8f1",
    theme_color: "#fbf8f1",
    icons: [
      { src: "/icon-192.png", sizes: "192x192", type: "image/png" },
      { src: "/icon-512.png", sizes: "512x512", type: "image/png" },
      { src: "/icon-maskable.png", sizes: "512x512", type: "image/png", purpose: "maskable" },
    ],
  };
}
