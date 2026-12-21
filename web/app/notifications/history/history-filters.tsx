"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useOptimistic, useTransition } from "react";
import { CheckboxField, SelectField } from "@/components/ui/field";
import { NOTIFICATION_TYPES } from "@/lib/notification-types";

type Filters = { type?: string; unread: boolean };

export function HistoryFilters(asked: Filters) {
  const t = useTranslations("Notifications");
  const router = useRouter();
  // Le choix se voit tout de suite, la liste suit.
  const [{ type = "", unread }, choose] = useOptimistic(asked);
  const [, startTransition] = useTransition();
  function show(type: string, unread: boolean) {
    startTransition(() => {
      choose({ type, unread });
      const query = new URLSearchParams({
        ...(type && { type }),
        ...(unread && { unread: "true" }),
      });
      router.push(`/notifications/history?${query}`);
    });
  }
  return (
    <div className="flex flex-col gap-3">
      <SelectField
        label={t("type")}
        value={type}
        onChange={({ target }) => show(target.value, unread)}
      >
        <option value="">{t("allTypes")}</option>
        {NOTIFICATION_TYPES.map((name) => (
          <option key={name} value={name}>
            {t(`types.${name}`)}
          </option>
        ))}
      </SelectField>
      <CheckboxField
        label={t("onlyUnread")}
        checked={unread}
        onChange={({ target }) => show(type, target.checked)}
      />
    </div>
  );
}
