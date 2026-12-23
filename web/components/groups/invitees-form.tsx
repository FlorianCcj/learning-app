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
import { useErrorText } from "@/lib/use-error-text";

/** Avec le texte qui l'a donné : après une correction, l'aperçu ne dit plus rien de la liste. */
type Preview = components["schemas"]["InviteesPreviewAnswer"] & { of: string };

const skippedIn = ({ lines }: Preview) =>
  lines.filter(({ line }) => line === "unknown").length;

/** Une liste collée : l'aperçu dit ce que devient chaque ligne, sans jamais dire si une adresse
 * a un compte (D-62, CA-43). Sans `groupId`, le formulaire crée le groupe. `byAddress` : l'instance
 * prouve les adresses, on peut aussi en donner (D-163). */
export function InviteesForm({ groupId, byAddress }: { groupId?: string; byAddress: boolean }) {
  const t = useTranslations("Groups");
  const errorText = useErrorText();
  const router = useRouter();
  const name = useRef<HTMLInputElement>(null);
  const list = useRef<HTMLTextAreaElement>(null);
  const [preview, setPreview] = useState<Preview>();
  const [sent, setSent] = useState<number>();
  const [notSent, setNotSent] = useState(false);
  const invitees = () => list.current?.value ?? "";
  const skipped = preview ? skippedIn(preview) : 0;

  async function read(typed: string) {
    const { data, refusal } = await attempt(
      browserApi.POST("/api/groups/invitees/preview", { body: { invitees: typed } }),
    );
    if (refusal) return { refusal };
    return { found: { ...data, of: typed } };
  }

  /** Rien si la liste a changé pendant que l'aperçu arrivait. */
  function show(found: Preview | undefined, unsent: boolean) {
    const current = found?.of === invitees();
    setPreview(current ? found : undefined);
    setNotSent(current && unsent);
  }

  const { run: look, refusal: notSeen } = useAction(async () => {
    setNotSent(false);
    const { found, refusal } = await read(invitees());
    show(found, false);
    return refusal;
  });

  const { onSubmit, refusal } = useSend(async () => {
    setSent(undefined);
    const typed = invitees();
    // Des lignes seraient ignorées sans que personne ne l'ait vu : on les montre, et un second
    // appui envoie.
    if (typed.trim() && preview?.of !== typed) {
      const { found, refusal } = await read(typed);
      if (refusal) return refusal;
      if (skippedIn(found) > 0) {
        show(found, true);
        return;
      }
    }
    if (!groupId) {
      const { data, refusal } = await attempt(
        browserApi.POST("/api/groups", {
          body: { name: name.current?.value ?? "", invitees: typed },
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
        body: { invitees: typed },
      }),
    );
    if (refusal) return refusal;
    setSent(data.sent);
    show(undefined, false);
    if (list.current) list.current.value = "";
    router.refresh();
  });

  const problem = refusal ?? notSeen;
  const submit = groupId ? t("invite") : t("create");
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
            errorText(refusal)
          }
        />
      )}
      <TextAreaField
        ref={list}
        label={t("invitees")}
        hint={t(byAddress ? "inviteesHint" : "inviteesHintPseudonyms")}
        rows={5}
        onChange={() => show(undefined, false)}
      />
      <Button variant="secondary" onClick={look}>
        {t("preview")}
      </Button>
      {/* Toujours là, même vide : une zone qui apparaît avec son contenu n'est pas annoncée. */}
      <section className="flex w-full flex-col gap-2" aria-live="polite">
        {preview && (
          <>
            {notSent && (
              <Message kind="warning">
                {t("notSentYet", { count: skipped, button: submit })}
              </Message>
            )}
            <p className="font-semibold">{t("toInvite", { count: preview.to_invite })}</p>
            {!byAddress && skipped > 0 && <p>{t("inviteOthers")}</p>}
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
          </>
        )}
      </section>
      {problem && !(refusal && fieldOf(refusal, ["name"])) && (
        <Message kind="error">{errorText(problem)}</Message>
      )}
      {sent !== undefined && <Message>{t("sent", { count: sent })}</Message>}
      <Button type="submit">{submit}</Button>
    </form>
  );
}
