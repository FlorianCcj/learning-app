import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { NotificationList } from "@/components/notifications/notification-list";
import { Screen } from "@/components/screen";
import { ButtonLink } from "@/components/ui/button";
import { getNotifications, type NotificationType } from "../data";
import { HistoryFilters } from "./history-filters";

const SIZE = 50;

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Notifications"))("historyTitle") };
}

/** Tout ce que j'ai reçu, lu ou non (D-118). */
export default async function HistoryPage({
  searchParams,
}: PageProps<"/notifications/history">) {
  const asked = await searchParams;
  const only = (name: string) => (typeof asked[name] === "string" ? asked[name] : undefined);
  const type = (only("type") || undefined) as NotificationType | undefined;
  const unread = only("unread") === "true";
  const [t, found] = await Promise.all([
    getTranslations("Notifications"),
    getNotifications({ type, unread, before: only("before"), size: SIZE }),
  ]);
  const older = new URLSearchParams({
    ...(type && { type }),
    ...(unread && { unread: "true" }),
    ...(found.length === SIZE && { before: found[SIZE - 1].id }),
  });

  return (
    <Screen title={t("historyTitle")} back={{ href: "/notifications", label: t("title") }}>
      <HistoryFilters type={type} unread={unread} />
      {found.length === 0 ? <p>{t("noneEver")}</p> : <NotificationList notifications={found} />}
      {found.length === SIZE && (
        <div>
          <ButtonLink href={`/notifications/history?${older}`} variant="secondary">
            {t("older")}
          </ButtonLink>
        </div>
      )}
    </Screen>
  );
}
