"use client";

import { useLocale, useTranslations } from "next-intl";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useSyncExternalStore } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useAction } from "@/lib/use-send";

export type Notification = components["schemas"]["NotificationAnswer"];

const PAGES: Record<components["schemas"]["Opens"], (id: string) => string> = {
  deck: (id) => `/decks/${id}`,
  // L'API donne le deck d'une carte, ou les cartes partagées une à une.
  card: () => "/shared-cards",
  shared_cards: () => "/shared-cards",
  label: (id) => `/labels/${id}`,
  card_error: (id) => `/card-errors/${id}`,
  group: (id) => `/groups/${id}`,
  // Je n'ai peut-être pas encore accès à l'objet : la liste de ce qu'on me propose (D-67).
  transfer: () => "/me/transfers",
};

const never = () => () => {};
/** Le fuseau du lecteur. Le serveur ne le connaît pas : il écrit l'heure UTC, vite corrigée. */
const useTimeZone = () =>
  useSyncExternalStore(
    never,
    () => Intl.DateTimeFormat().resolvedOptions().timeZone,
    () => "UTC",
  );

/** Rangées par jour, les plus récentes d'abord (D-118). */
export function NotificationList({ notifications }: { notifications: Notification[] }) {
  const locale = useLocale();
  const timeZone = useTimeZone();
  const day = new Intl.DateTimeFormat(locale, { dateStyle: "full", timeZone });
  const time = new Intl.DateTimeFormat(locale, {
    timeStyle: "short",
    timeZone,
  });
  const days = Map.groupBy(notifications, ({ created_at }) => day.format(new Date(created_at)));

  return [...days].map(([date, shown]) => (
    <section key={date} className="flex flex-col gap-3">
      <h2 className="text-lg font-semibold">{date}</h2>
      <ul className="flex flex-col gap-3">
        {shown.map((notification) => (
          <li key={notification.id}>
            <Row
              notification={notification}
              time={time.format(new Date(notification.created_at))}
            />
          </li>
        ))}
      </ul>
    </section>
  ));
}

function Row({ notification, time }: { notification: Notification; time: string }) {
  const t = useTranslations("Notifications");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const { id, kind, params, target, read } = notification;
  const { run: markRead, refusal } = useAction(async () => {
    if (read) return;
    const refusal = await refused(
      browserApi.POST("/api/notifications/{notification_id}/read", {
        params: { path: { notification_id: id } },
      }),
    );
    if (!refusal) router.refresh();
    return refusal;
  });
  // Sans le nom du deck : la carte seule était partagée.
  const sentence = kind === "cards_reset" && !("name" in params) ? "cards_reset_alone" : kind;

  return (
    <Card className="flex flex-col items-start gap-2 wrap-anywhere">
      <p>
        {t(`kinds.${sentence}`, {
          actor: notification.actor ? `@${notification.actor}` : t("someone"),
          name: params.name ?? "",
          folder: params.folder ?? "",
          right: String(params.right ?? ""),
          count: Number(params.count ?? 0),
          days: Number(params.days ?? 0),
        })}
      </p>
      <div className="flex flex-wrap items-center gap-3 text-sm text-muted">
        <span>{time}</span>
        {!read && <Badge>{t("unread")}</Badge>}
        {!target && <span>{t("gone")}</span>}
      </div>
      <div className="flex flex-wrap items-center gap-3">
        {target && (
          <Link
            href={PAGES[target.kind](target.id)}
            onClick={() => void markRead()}
            className="inline-flex min-h-11 items-center underline"
          >
            {t("open")}
          </Link>
        )}
        {!read && (
          <Button variant="ghost" onClick={markRead}>
            {t("markRead")}
          </Button>
        )}
      </div>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
    </Card>
  );
}

export function MarkAllRead() {
  const t = useTranslations("Notifications");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const { run, refusal } = useAction(async () => {
    const refusal = await refused(browserApi.POST("/api/notifications/read"));
    if (!refusal) router.refresh();
    return refusal;
  });
  return (
    <>
      <Button variant="ghost" onClick={run}>
        {t("allRead")}
      </Button>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
    </>
  );
}
