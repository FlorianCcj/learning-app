"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useRef, useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import { TextAreaField, TextField } from "@/components/ui/field";
import { browserApi } from "@/lib/api/browser";
import { attempt, fieldOf } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useAction, useSend } from "@/lib/use-send";

type Preview = components["schemas"]["InviteesPreviewAnswer"];

/** Une liste collée : l'aperçu dit ce que devient chaque ligne, sans jamais dire si une adresse
 * a un compte (D-62, CA-43). Sans `groupId`, le formulaire crée le groupe. */
export function InviteesForm({ groupId }: { groupId?: string }) {
  const t = useTranslations("Groups");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const name = useRef<HTMLInputElement>(null);
  const list = useRef<HTMLTextAreaElement>(null);
  const [preview, setPreview] = useState<Preview>();
  const [sent, setSent] = useState<number>();
  const invitees = () => list.current?.value ?? "";

  const { run: look, refusal: notSeen } = useAction(async () => {
    const { data, refusal } = await attempt(
      browserApi.POST("/api/groups/invitees/preview", { body: { invitees: invitees() } }),
    );
    setPreview(data);
    return refusal;
  });

  const { onSubmit, refusal } = useSend(async () => {
    if (!groupId) {
      const { data, refusal } = await attempt(
        browserApi.POST("/api/groups", {
          body: { name: name.current?.value ?? "", invitees: invitees() },
        }),
      );
      if (refusal) {
        if (fieldOf(refusal, ["name"]) || refusal.code === "group_name_taken")
          name.current?.focus();
        return refusal;
      }
      router.push(`/groups/${data.id}`);
      return;
    }
    const { data, refusal } = await attempt(
      browserApi.POST("/api/groups/{group_id}/invitations", {
        params: { path: { group_id: groupId } },
        body: { invitees: invitees() },
      }),
    );
    if (refusal) return refusal;
    setSent(data.sent);
    setPreview(undefined);
    if (list.current) list.current.value = "";
    router.refresh();
  });

  const problem = refusal ?? notSeen;
  return (
    <form onSubmit={onSubmit} noValidate className="flex flex-col items-start gap-3">
      {!groupId && (
        <TextField
          ref={name}
          label={t("name")}
          autoComplete="off"
          error={
            refusal &&
            (fieldOf(refusal, ["name"]) || refusal.code === "group_name_taken") &&
            errors(refusal.code, { limit: refusal.limit })
          }
        />
      )}
      <TextAreaField
        ref={list}
        label={t("invitees")}
        hint={t("inviteesHint")}
        rows={5}
        onChange={() => setPreview(undefined)}
      />
      <Button variant="secondary" onClick={look}>
        {t("preview")}
      </Button>
      {preview && (
        <section className="flex w-full flex-col gap-2" aria-live="polite">
          <p className="font-semibold">{t("toInvite", { count: preview.to_invite })}</p>
          <ul className="flex flex-col gap-1">
            {preview.lines.map((line, index) => (
              <li key={`${index}`} className="flex flex-wrap items-center gap-2 wrap-anywhere">
                <span>{line.text}</span>
                <Badge icon={line.line === "unknown" ? "warning" : undefined}>
                  {t(`lines.${line.line}`)}
                </Badge>
              </li>
            ))}
          </ul>
        </section>
      )}
      {problem && !(refusal && fieldOf(refusal, ["name"])) && (
        <Message kind="error">{errors(problem.code, { limit: problem.limit })}</Message>
      )}
      {sent !== undefined && <Message>{t("sent", { count: sent })}</Message>}
      <Button type="submit">{groupId ? t("invite") : t("create")}</Button>
    </form>
  );
}
