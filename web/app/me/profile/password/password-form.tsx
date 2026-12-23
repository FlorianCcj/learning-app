"use client";

import { useTranslations } from "next-intl";
import { useState } from "react";
import { PasswordField } from "@/components/account/password-field";
import { Button } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { fieldOf, refused } from "@/lib/api/refusal";
import { ratings } from "@/lib/review/ratings";
import { useErrorText } from "@/lib/use-error-text";
import { useSend } from "@/lib/use-send";

/** Le début des codes de refus : « password_too_short » concerne le nouveau. */
const NAMES = ["current_password", "password"] as const;

export function PasswordForm({ minChars }: { minChars: number }) {
  const t = useTranslations("Password");
  const account = useTranslations("Account");
  const errorText = useErrorText();
  const [changed, setChanged] = useState(false);
  const { onSubmit, refusal } = useSend(async ({ currentTarget: form }) => {
    setChanged(false);
    const [current, next] = NAMES.map((name) => form.elements.namedItem(name) as HTMLInputElement);
    const body = { current_password: current.value, new_password: next.value };
    // Avant : la session de cet appareil change aussi. Une note qui ne part pas attend son tour,
    // sans empêcher de se protéger.
    await ratings.retry();
    const refusal = await refused(browserApi.PUT("/api/auth/password", { body }));
    if (refusal) {
      const field = fieldOf(refusal, NAMES);
      if (field) (field === "password" ? next : current).focus();
      else form.scrollIntoView();
      return refusal;
    }
    current.value = next.value = "";
    setChanged(true);
  });
  const field = fieldOf(refusal, NAMES);
  const error = refusal && errorText(refusal);

  return (
    // method="post" : envoyé avant que la page soit prête, le mot de passe n'ira pas dans l'adresse.
    <form onSubmit={onSubmit} method="post" noValidate className="flex flex-col gap-5">
      {error && !field && <Message kind="error">{error}</Message>}
      <PasswordField
        name="current_password"
        label={t("current")}
        showLabel={t("showCurrent")}
        autoComplete="current-password"
        error={field === "current_password" && error}
      />
      <PasswordField
        label={t("new")}
        showLabel={t("showNew")}
        autoComplete="new-password"
        hint={account("aboutPassword", { min: minChars })}
        error={field === "password" && error}
      />
      <div>
        <Button type="submit">{t("change")}</Button>
      </div>
      <div role="status">{changed && <Message>{t("changed")}</Message>}</div>
    </form>
  );
}
