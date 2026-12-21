"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { ChoiceField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import { useAction } from "@/lib/use-send";
import { TrackingNotice } from "./tracking-notice";

/** Accepter demande de choisir si l'on montre son nom : rien n'est coché d'avance (D-96). */
type Props = { invitationId: string; groupId: string; trackedBy: string[] };

export function InvitationAnswer({ invitationId, groupId, trackedBy }: Props) {
  const t = useTranslations("Groups");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const [show, setShow] = useState<"" | "yes" | "no">("");
  const [share, setShare] = useState(true);

  const { run, refusal } = useAction(async (accept: boolean) => {
    const refusal = await refused(
      browserApi.POST("/api/group-invitations/{invitation_id}/answer", {
        params: { path: { invitation_id: invitationId } },
        body: { accept, show_name: show === "" ? null : show === "yes", share_progress: share },
      }),
    );
    if (refusal) return refusal;
    if (accept) router.push(`/groups/${groupId}`);
    router.refresh();
  });

  return (
    <div className="flex flex-col items-start gap-3">
      <ChoiceField
        label={t("showName")}
        options={[
          { value: "yes", label: t("yes") },
          { value: "no", label: t("no") },
        ]}
        value={show}
        onChange={setShow}
      />
      <p className="text-sm text-muted">{t("showNameHint")}</p>
      <TrackingNotice trackedBy={trackedBy} share={share} onShare={setShare} />
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
      <div className="flex flex-wrap gap-3">
        <Button onClick={() => run(true)}>{t("accept")}</Button>
        <Button variant="ghost" onClick={() => run(false)}>
          {t("decline")}
        </Button>
      </div>
    </div>
  );
}
