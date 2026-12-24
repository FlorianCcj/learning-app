import { getMe } from "@/app/decks/data";
import { LeavingScreen } from "@/components/account/leaving-screen";
import type { Metadata, Viewport } from "next";
import { NextIntlClientProvider } from "next-intl";
import { getLocale, getTranslations } from "next-intl/server";
import { headers } from "next/headers";
import Link from "next/link";
import {
  Atkinson_Hyperlegible,
  Fraunces,
  Fredoka,
  Geist_Mono,
  Kalam,
  Nunito,
  Source_Sans_3,
} from "next/font/google";
import { Bell } from "@/components/notifications/bell";
import { RatingsStatus } from "@/components/review/ratings-status";
import { AppearanceKeeper } from "./appearance-keeper";
import { appearanceScript } from "./appearance";
import "./globals.css";

// Polices auto-hébergées par next/font : aucun appel à Google à l'exécution (D-48).
// Fiche, le style par défaut, est préchargé ; Cahier et Jeu se chargent à la demande.
const fraunces = Fraunces({ subsets: ["latin"], variable: "--font-fraunces" });
const sourceSans = Source_Sans_3({ subsets: ["latin"], variable: "--font-source-sans" });
const geistMono = Geist_Mono({ subsets: ["latin"], variable: "--font-geist-mono" });
const kalam = Kalam({
  subsets: ["latin"],
  weight: ["400", "700"],
  variable: "--font-kalam",
  preload: false,
});
const atkinson = Atkinson_Hyperlegible({
  subsets: ["latin"],
  weight: ["400", "700"],
  variable: "--font-atkinson",
  preload: false,
});
const fredoka = Fredoka({ subsets: ["latin"], variable: "--font-fredoka", preload: false });
const nunito = Nunito({ subsets: ["latin"], variable: "--font-nunito", preload: false });

const fontVariables = [fraunces, sourceSans, geistMono, kalam, atkinson, fredoka, nunito]
  .map((f) => f.variable)
  .join(" ");

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations("App");
  return {
    title: { default: t("name"), template: `%s · ${t("name")}` },
    description: t("description"),
    // Sur iPhone, une app installée s'ouvre sans la barre de Safari.
    appleWebApp: { capable: true, title: t("name") },
  };
}

// Couleur de la barre du navigateur : fond du style Fiche, clair ou sombre.
export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#fbf8f1" },
    { media: "(prefers-color-scheme: dark)", color: "#1a1714" },
  ],
};

export default async function RootLayout({ children }: LayoutProps<"/">) {
  const [t, settings, me] = await Promise.all([
    getTranslations("App"),
    getTranslations("Settings"),
    getMe().catch(() => undefined),
  ]);
  const eraseAt = me?.profile?.erase_at;
  // Posé par proxy.ts. Lire les en-têtes garantit aussi une page calculée à chaque visite.
  const nonce = (await headers()).get("x-nonce") ?? undefined;

  return (
    <html
      lang={await getLocale()}
      data-style="fiche"
      data-theme="light"
      suppressHydrationWarning
      className={`${fontVariables} h-full antialiased`}
    >
      <head>
        {/* Pose style et thème avant le premier affichage : pas de flash. */}
        <script
          nonce={nonce}
          suppressHydrationWarning // le navigateur cache le nonce aux scripts, React le croit perdu
          dangerouslySetInnerHTML={{ __html: appearanceScript }}
        />
      </head>
      <body className="min-h-full flex flex-col">
        <AppearanceKeeper />
        <NextIntlClientProvider>
          <header className="flex flex-wrap items-center justify-between gap-4 border-b border-border px-6 py-3">
            <Link href="/" className="font-head text-xl">
              {t("name")}
            </Link>
            <div className="flex flex-wrap items-center gap-x-5">
              <Bell />
              <Link href="/me/settings" className="inline-flex min-h-11 items-center underline">
                {settings("title")}
              </Link>
            </div>
          </header>
          <RatingsStatus />
          {eraseAt ? <LeavingScreen eraseAt={eraseAt} /> : children}
        </NextIntlClientProvider>
      </body>
    </html>
  );
}
