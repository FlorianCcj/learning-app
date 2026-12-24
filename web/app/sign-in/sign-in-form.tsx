"use client";

import { useTranslations } from "next-intl";
import { PasswordField } from "@/components/account/password-field";
import { Button } from "@/components/ui/button";
import { TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt } from "@/lib/api/refusal";
import { useErrorText } from "@/lib/use-error-text";
import { useSend } from "@/lib/use-send";

/** `destination` vient de l'adresse de la page : l'API vérifie qu'elle reste sur ce site. */
export function SignInForm({ destination }: { destination?: string }) {
  const t = useTranslations("Account");
  const errorText = useErrorText();
  const { onSubmit, refusal } = useSend(async ({ currentTarget: form }) => {
    const typed = new FormData(form);
    const { data, refusal } = await attempt(
      browserApi.POST("/api/auth/sign-in", {
        body: {
          identifier: String(typed.get("identifier")),
          password: String(typed.get("password")),
          destination,
        },
      }),
    );
    if (refusal) return refusal;
    // Une page entière : rien ne reste de la session d'avant.
    window.location.assign(data.destination);
  });

  return (
    // method="post" : envoyé avant que la page soit prête, le mot de passe n'ira pas dans l'adresse.
    <form onSubmit={onSubmit} method="post" noValidate className="flex flex-col gap-5">
      {refusal && <Message kind="error">{errorText(refusal)}</Message>}
      <TextField
        name="identifier"
        label={t("identifier")}
        autoComplete="username"
        autoCapitalize="none"
        autoCorrect="off"
        spellCheck={false}
      />
      <PasswordField autoComplete="current-password" />
      <div>
        <Button type="submit">{t("signIn")}</Button>
      </div>
    </form>
  );
}
