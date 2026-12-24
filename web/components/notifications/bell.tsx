import { getTranslations } from "next-intl/server";
import Link from "next/link";
import { getMe } from "@/app/decks/data";
import { Icon } from "@/components/ui/icon";

/** En haut de chaque page, pour qui a un compte (D-99). Sans l'API, la page reste utilisable. */
export async function Bell() {
  const [t, me] = await Promise.all([
    getTranslations("Notifications"),
    getMe().catch(() => undefined),
  ]);
  if (!me?.profile) return null;
  const count = me.profile.unread_notifications;
  return (
    <Link href="/notifications" className="inline-flex min-h-11 items-center gap-2 underline">
      <Icon name="bell" />
      <span>{t("title")}</span>
      {count > 0 && <span className="badge">{t("unreadCount", { count })}</span>}
    </Link>
  );
}
