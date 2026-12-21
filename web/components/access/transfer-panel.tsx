"use client";

import { useLocale, useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { ConfirmButton } from "@/components/ui/confirm";
import { TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useAction, useSend } from "@/lib/use-send";
import type { Target } from "./types";
import { useErrorText } from "@/lib/use-error-text";

type State = components["schemas"]["TransferAnswer"] | null;

/** Pour le créateur seul : proposer le rôle, suivre la réponse, annuler (D-67). */
export function TransferPanel({ target, state }: { target: Target; state: State }) {
  const t = useTranslations("Transfer");
  const errorText = useErrorText();
  const locale = useLocale();
  const router = useRouter();
  const date = new Intl.DateTimeFormat(locale, { dateStyle: "long" });
  const path = { kind: target.kind, target_id: target.id };

  async function offer(to: string) {
    const refusal = await refused(
      browserApi.PUT("/api/transfers/{kind}/{target_id}", { params: { path }, body: { to } }),
    );
    if (refusal) return refusal;
    router.refresh();
  }

  const { onSubmit, refusal } = useSend(async ({ currentTarget: form }) =>
    offer(String(new FormData(form).get("to") ?? "")),
  );
  const { run: suggest, refusal: suggestRefusal } = useAction(offer);

  async function cancel() {
    const refusal = await refused(
      browserApi.DELETE("/api/transfers/{kind}/{target_id}", { params: { path } }),
    );
    if (refusal) return refusal;
    router.refresh();
  }

  const shown = refusal ?? suggestRefusal;
  return (
    <section className="flex flex-col items-start gap-3">
      <h2 className="text-xl">{t("title")}</h2>
      <p>{t("about")}</p>
      {state?.candidate && state.answer_by && (
        <Message>
          {t("waiting", {
            name: `@${state.candidate}`,
            date: date.format(new Date(state.answer_by)),
          })}
        </Message>
      )}
      {state?.suggested && state.offered_at && (
        <>
          <Message kind="warning">
            {t("suggested", {
              name: `@${state.suggested}`,
              date: date.format(new Date(state.offered_at)),
            })}
          </Message>
          <Button onClick={() => suggest(state.suggested ?? "")}>
            {t("offerTo", { name: `@${state.suggested}` })}
          </Button>
        </>
      )}
      <form onSubmit={onSubmit} noValidate className="flex flex-col items-start gap-3">
        <TextField
          name="to"
          label={state ? t("someoneElse") : t("to")}
          autoComplete="off"
          required
        />
        <Button type="submit" variant="secondary">
          {t("offer")}
        </Button>
      </form>
      {shown && <Message kind="error">{errorText(shown)}</Message>}
      {state && (
        <ConfirmButton label={t("cancel")} variant="secondary" onConfirm={cancel}>
          {t("cancelWarning")}
        </ConfirmButton>
      )}
    </section>
  );
}
