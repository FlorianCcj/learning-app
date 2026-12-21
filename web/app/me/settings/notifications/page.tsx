import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getNotificationSettings } from "@/app/notifications/data";
import { Screen } from "@/components/screen";
import { TypeSwitch } from "./type-switch";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Notifications"))("settingsTitle") };
}

export default async function NotificationSettingsPage() {
  const [t, settings, found] = await Promise.all([
    getTranslations("Notifications"),
    getTranslations("Settings"),
    getNotificationSettings(),
  ]);
  return (
    <Screen
      title={t("settingsTitle")}
      back={{ href: "/me/settings", label: settings("title") }}
    >
      <p>{t("aboutSettings")}</p>
      <ul className="flex flex-col gap-1">
        {found.map((setting) => (
          <li key={setting.type}>
            <TypeSwitch {...setting} />
          </li>
        ))}
      </ul>
    </Screen>
  );
}
