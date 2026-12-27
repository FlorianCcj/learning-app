"use client";

import { useTranslations } from "next-intl";
import { useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { TextAreaField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { fieldOf, refused } from "@/lib/api/refusal";
import { useSend } from "@/lib/use-send";
import { useErrorText } from "@/lib/use-error-text";

/** Dire à ceux qui peuvent modifier la carte qu'elle est fausse (D-106). */
export function ReportError({ cardId, onSaved }: { cardId: string; onSaved?: () => void }) {
  const t = useTranslations("CardError");
  const [shown, setShown] = useState<"form" | "sent">();
  return (
    <>
      <Button variant="secondary" onClick={() => setShown("form")}>
        {t("report")}
      </Button>
      <div role="status">{shown === "sent" && <Message>{t("sent")}</Message>}</div>
      {shown === "form" && (
        <ReportDialog
          cardId={cardId}
          onSent={() => {
            setShown("sent");
            onSaved?.();
          }}
          onClose={() => setShown(undefined)}
        />
      )}
    </>
  );
}

type Props = { cardId: string; onSent: () => void; onClose: () => void };

function ReportDialog({ cardId, onSent, onClose }: Props) {
  const t = useTranslations("CardError");
  const common = useTranslations("Confirm");
  const errorText = useErrorText();
  const message = useRef<HTMLTextAreaElement>(null);
  const { onSubmit, refusal } = useSend(async () => {
    const refusal = await refused(
      browserApi.POST("/api/cards/{card_id}/errors", {
        params: { path: { card_id: cardId } },
        body: { message: message.current?.value ?? "" },
      }),
    );
    if (refusal) message.current?.focus();
    else onSent();
    return refusal;
  });
  const error = refusal && errorText(refusal);
  const inField = fieldOf(refusal, ["message"]);

  return (
    <Dialog title={t("report")} onClose={onClose}>
      <form onSubmit={onSubmit} noValidate className="flex flex-col gap-5">
        {error && !inField && <Message kind="error">{error}</Message>}
        <TextAreaField
          ref={message}
          label={t("message")}
          hint={t("who")}
          error={inField && error}
        />
        <div className="flex flex-wrap gap-3">
          <Button type="submit">{t("send")}</Button>
          <Button variant="ghost" onClick={onClose}>
            {common("cancel")}
          </Button>
        </div>
      </form>
    </Dialog>
  );
}
