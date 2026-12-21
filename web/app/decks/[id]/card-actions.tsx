"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Menu } from "@/components/ui/menu";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt } from "@/lib/api/refusal";
import { useAction } from "@/lib/use-send";

type Props = { cardId: string; suspended: boolean; started: boolean };

/** Ce que je fais d'une carte, pour moi seulement (D-50). */
export function CardActions({ cardId, suspended, started }: Props) {
  const t = useTranslations("CardActions");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const [confirming, setConfirming] = useState(false);
  const params = { path: { card_id: cardId } };

  const { run, refusal } = useAction(async (action: "suspend" | "resume" | "reset") => {
    const call = {
      suspend: () => browserApi.PUT("/api/cards/{card_id}/suspension", { params }),
      resume: () => browserApi.DELETE("/api/cards/{card_id}/suspension", { params }),
      reset: () => browserApi.DELETE("/api/cards/{card_id}/progress", { params }),
    }[action];
    const { refusal } = await attempt(
      call().then(({ error }) => (error ? { error } : { data: true })),
    );
    if (refusal) return refusal;
    setConfirming(false);
    router.refresh();
  });

  return (
    // Un changement d'état referme le menu.
    <Menu key={`${suspended}-${started}`} title={t("title")}>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
      {confirming ? (
        <>
          <Message>{t("resetWarning")}</Message>
          <Button variant="danger" onClick={() => run("reset")}>
            {t("reset")}
          </Button>
          <Button variant="ghost" onClick={() => setConfirming(false)}>
            {t("cancel")}
          </Button>
        </>
      ) : (
        <>
          <Button variant="secondary" onClick={() => run(suspended ? "resume" : "suspend")}>
            {suspended ? t("resume") : t("suspend")}
          </Button>
          {started && (
            <Button variant="secondary" onClick={() => setConfirming(true)}>
              {t("reset")}
            </Button>
          )}
        </>
      )}
    </Menu>
  );
}
