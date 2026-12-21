"use client";

import { useTranslations } from "next-intl";
import { CheckboxField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";

type Props = { trackedBy: string[]; share: boolean; onShare: (share: boolean) => void };

/** Avant d'entrer : qui verra la progression, et la possibilité de ne pas la partager (D-115). */
export function TrackingNotice({ trackedBy, share, onShare }: Props) {
  const t = useTranslations("Tracking");
  if (trackedBy.length === 0) return null;
  return (
    <div className="flex flex-col gap-2">
      <Message>
        {t("visibleTo", { names: trackedBy.map((name) => `@${name}`).join(", ") })}
      </Message>
      <CheckboxField
        label={t("shareProgress")}
        checked={share}
        onChange={({ target }) => onShare(target.checked)}
      />
    </div>
  );
}
