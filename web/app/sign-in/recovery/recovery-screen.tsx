"use client";

import { useTranslations } from "next-intl";
import { useState } from "react";
import { CodesScreen } from "@/components/account/codes-screen";
import { PasswordField } from "@/components/account/password-field";
import { Screen } from "@/components/screen";
import { Button } from "@/components/ui/button";
import { TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, fieldOf, unanswered } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useErrorText } from "@/lib/use-error-text";
import { useSend } from "@/lib/use-send";

type Recovered = components["schemas"]["SignedInWithCodes"];
type Props = { minChars: number; destination?: string };

/** Un code de secours et un nouveau mot de passe, puis la nouvelle série de codes (D-160). */
export function RecoveryScreen({ minChars, destination }: Props) {
  const t = useTranslations("RecoveryCodes");
  const account = useTranslations("Account");
  const [recovered, setRecovered] = useState<Recovered>();
  const wanted = destination ? `?next=${encodeURIComponent(destination)}` : "";

  if (recovered) {
    return (
      <CodesScreen
        about={t("recovered")}
        codes={recovered.recovery_codes}
        destination={recovered.destination}
      />
    );
  }
  return (
    <Screen
      title={t("forgotten")}
      back={{ href: `/sign-in${wanted}`, label: account("signInTitle") }}
    >
      <p>{t("aboutForgotten")}</p>
      <RecoveryForm minChars={minChars} destination={destination} onRecovered={setRecovered} />
      <p className="text-sm text-muted">{t("noCode")}</p>
    </Screen>
  );
}

function RecoveryForm({
  minChars,
  destination,
  onRecovered,
}: Props & { onRecovered: (recovered: Recovered) => void }) {
  const t = useTranslations("RecoveryCodes");
  const account = useTranslations("Account");
  const password = useTranslations("Password");
  const errorText = useErrorText();
  const { onSubmit, refusal } = useSend(async ({ currentTarget: form }) => {
    const typed = new FormData(form);
    const { data, refusal } = await attempt(
      browserApi.POST("/api/auth/recovery", {
        body: {
          identifier: String(typed.get("identifier")),
          recovery_code: String(typed.get("recovery_code")),
          new_password: String(typed.get("password")),
          destination,
        },
      }),
    );
    if (refusal) {
      const field = fieldOf(refusal, ["password"]);
      if (field) (form.elements.namedItem(field) as HTMLInputElement).focus();
      else form.scrollIntoView();
      return unanswered(refusal, "recovery_unanswered");
    }
    onRecovered(data);
  });
  const field = fieldOf(refusal, ["password"]);
  const error = refusal && errorText(refusal);

  return (
    // method="post" : envoyé avant que la page soit prête, rien n'ira dans l'adresse.
    <form onSubmit={onSubmit} method="post" noValidate className="flex flex-col gap-5">
      {error && !field && <Message kind="error">{error}</Message>}
      <TextField
        name="identifier"
        label={account("identifier")}
        autoComplete="username"
        autoCapitalize="none"
        autoCorrect="off"
        spellCheck={false}
      />
      <TextField
        name="recovery_code"
        label={t("code")}
        hint={t("aboutCode")}
        autoComplete="off"
        autoCapitalize="none"
        autoCorrect="off"
        spellCheck={false}
      />
      <PasswordField
        label={password("new")}
        showLabel={password("showNew")}
        autoComplete="new-password"
        hint={account("aboutPassword", { min: minChars })}
        error={field && error}
      />
      <div>
        <Button type="submit">{t("recover")}</Button>
      </div>
    </form>
  );
}
