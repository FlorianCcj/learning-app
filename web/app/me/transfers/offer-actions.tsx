"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { ConfirmButton } from "@/components/ui/confirm";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import { useAction } from "@/lib/use-send";

export function OfferActions({ id }: { id: string }) {
  const t = useTranslations("Transfer");
  const errors = useTranslations("Errors");
  const router = useRouter();

  async function answer(accept: boolean) {
    const refusal = await refused(
      browserApi.POST("/api/transfers/{transfer_id}/answer", {
        params: { path: { transfer_id: id } },
        body: { accept },
      }),
    );
    if (refusal) return refusal;
    router.refresh();
  }
  const { run, refusal } = useAction(answer);

  return (
    <div className="flex flex-col items-start gap-3">
      <div className="flex flex-wrap gap-3">
        <ConfirmButton label={t("accept")} variant="secondary" onConfirm={() => answer(true)}>
          {t("acceptWarning")}
        </ConfirmButton>
        <Button variant="ghost" onClick={() => run(false)}>
          {t("decline")}
        </Button>
      </div>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
    </div>
  );
}
