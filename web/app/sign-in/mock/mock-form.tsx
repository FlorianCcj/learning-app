"use client";

import { useTranslations } from "next-intl";
import { useRef } from "react";
import { Button } from "@/components/ui/button";
import { TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt } from "@/lib/api/refusal";
import { useSend } from "@/lib/use-send";

export function MockForm() {
  const t = useTranslations("Account");
  const errors = useTranslations("Errors");
  const email = useRef<HTMLInputElement>(null);
  const { onSubmit, refusal } = useSend(async () => {
    const body = { email: email.current?.value ?? "" };
    const { data, refusal } = await attempt(browserApi.POST("/api/auth/mock", { body }));
    if (refusal) return refusal;
    // Une page entière, comme au retour du vrai Google : rien ne reste de la session d'avant.
    window.location.assign(data.destination);
  });

  return (
    // Le navigateur refuse lui-même une adresse mal écrite.
    <form onSubmit={onSubmit} className="flex flex-col items-start gap-5">
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
      <TextField
        ref={email}
        type="email"
        label={t("email")}
        defaultValue="nina@example.com"
        required
        autoComplete="off"
      />
      <Button type="submit">{t("continue")}</Button>
    </form>
  );
}
