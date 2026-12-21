"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useId, useState } from "react";
import { Button } from "@/components/ui/button";
import { CheckboxField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useAction } from "@/lib/use-send";

type Setting = components["schemas"]["SettingAnswer"];
const REASONS = ["transfer", "catalog_removal", "class_tracking"] as const;

/** Un type imposé montre son interrupteur bloqué, et dit pourquoi seulement si on le demande
 * (D-117). */
export function TypeSwitch({ type, enabled, imposed }: Setting) {
  const t = useTranslations("Notifications");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const reason = REASONS.find((name) => name === type);
  const explanation = useId();
  const [open, setOpen] = useState(false);
  const [on, setOn] = useState(enabled);
  const { run, refusal } = useAction(async (wanted: boolean) => {
    setOn(wanted);
    const refusal = await refused(
      browserApi.PUT("/api/notifications/settings/{type}", {
        params: { path: { type } },
        body: { enabled: wanted },
      }),
    );
    if (refusal) setOn(!wanted);
    else router.refresh();
    return refusal;
  });

  return (
    <div className="flex flex-col gap-1">
      <div className="flex flex-wrap items-center gap-x-3">
        <CheckboxField
          role="switch"
          label={t(`types.${type}`)}
          checked={on}
          disabled={imposed}
          onChange={({ target }) => void run(target.checked)}
        />
        {imposed && (
          <Button
            variant="ghost"
            icon="info"
            aria-expanded={open}
            aria-controls={explanation}
            onClick={() => setOpen(!open)}
          >
            <span className="sr-only">{t("about", { type: t(`types.${type}`) })}</span>
          </Button>
        )}
      </div>
      <div id={explanation} role="status">
        {open && reason && (
          <p className="text-sm text-muted">
            <strong>{t("alwaysOn")}</strong> {t(`reasons.${reason}`)}
          </p>
        )}
      </div>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
    </div>
  );
}
