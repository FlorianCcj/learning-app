import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { MarkAllRead, NotificationList } from "@/components/notifications/notification-list";
import { Screen } from "@/components/screen";
import { ButtonLink } from "@/components/ui/button";
import { getNotifications } from "./data";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Notifications"))("title") };
}

/** La cloche : ce que je n'ai pas encore lu (D-118). */
export default async function NotificationsPage() {
  const [t, unread] = await Promise.all([
    getTranslations("Notifications"),
    getNotifications({ unread: true }),
  ]);
  return (
    <Screen title={t("title")}>
      {unread.length === 0 ? <p>{t("none")}</p> : <NotificationList notifications={unread} />}
      <div className="flex flex-wrap gap-3">
        <ButtonLink href="/notifications/history" variant="secondary">
          {t("history")}
        </ButtonLink>
        {unread.length > 0 && <MarkAllRead />}
        <ButtonLink href="/me/settings/notifications" variant="ghost">
          {t("settingsTitle")}
        </ButtonLink>
      </div>
    </Screen>
  );
}
