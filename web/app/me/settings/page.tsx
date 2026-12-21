import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Suspense } from "react";
import { getMe } from "@/app/decks/data";
import { Screen } from "@/components/screen";
import { ButtonLink } from "@/components/ui/button";
import { AppVersion } from "./app-version";
import { AppearancePicker } from "./appearance-picker";
import { LanguagePicker } from "./language-picker";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Settings"))("title") };
}

export default async function SettingsPage() {
  const [t, nav, notifications, { kind }] = await Promise.all([
    getTranslations("Settings"),
    getTranslations("Nav"),
    getTranslations("Notifications"),
    getMe(),
  ]);
  return (
    <Screen title={t("title")} back={{ href: "/me", label: nav("me") }}>
      <section className="flex flex-col gap-5">
        <h2 className="text-xl">{t("appearance")}</h2>
        <AppearancePicker />
        <p className="text-sm text-muted">{t("onThisDevice")}</p>
      </section>
      <section className="flex flex-col gap-5">
        <h2 className="text-xl">{t("language")}</h2>
        <LanguagePicker />
        <p className="text-sm text-muted">{t("aboutLanguage")}</p>
      </section>
      {kind === "account" && (
        <section className="flex flex-col items-start gap-3">
          <h2 className="text-xl">{notifications("title")}</h2>
          <ButtonLink href="/me/settings/notifications" variant="secondary">
            {notifications("settingsTitle")}
          </ButtonLink>
        </section>
      )}
      <section className="flex flex-col gap-3">
        <h2 className="text-xl">{t("about")}</h2>
        <p>
          <Suspense fallback="…">
            <AppVersion />
          </Suspense>
        </p>
      </section>
    </Screen>
  );
}
