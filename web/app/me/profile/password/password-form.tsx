"use client";

import { useTranslations } from "next-intl";
import { useEffect, useRef, useState } from "react";
import { PasswordField } from "@/components/account/password-field";
import { RecoveryCodes } from "@/components/account/recovery-codes";
import { Button } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, fieldOf, refused, shownCode } from "@/lib/api/refusal";
import { ratings } from "@/lib/review/ratings";
import { useErrorText } from "@/lib/use-error-text";
import { useAction, useSend } from "@/lib/use-send";

/** Le début des codes de refus : « password_too_short » concerne le nouveau. */
const NAMES = ["current_password", "password"] as const;

/** Une fois changé : le nouveau mot de passe, gardé ici le temps de recevoir les codes, puis eux. */
type Changed = { password: string } | { codes: string[] };

export function PasswordForm({ minChars }: { minChars: number }) {
  const t = useTranslations("Password");
  const recovery = useTranslations("RecoveryCodes");
  const account = useTranslations("Account");
  const errorText = useErrorText();
  const title = useRef<HTMLHeadingElement>(null);
  const [changed, setChanged] = useState<Changed>();
  const codes = changed && "codes" in changed ? changed.codes : undefined;
  useEffect(() => {
    if (codes) title.current?.focus();
  }, [codes]);

  // Les anciens codes ne marchent déjà plus : tout ce qui n'est pas une série est un échec.
  const receiving = useAction(async (password: string) => {
    const body = { current_password: password };
    const { data, refusal } = await attempt(browserApi.POST("/api/auth/recovery-codes", { body }));
    if (data?.state !== "ready") {
      const detail = refusal && shownCode(refusal);
      return { code: "codes_not_received", limit: 0, detail };
    }
    setChanged({ codes: data.recovery_codes });
  });

  const { onSubmit, refusal } = useSend(async ({ currentTarget: form }) => {
    const [current, next] = NAMES.map((name) => form.elements.namedItem(name) as HTMLInputElement);
    const body = { current_password: current.value, new_password: next.value };
    // La session de cet appareil change aussi : les notes en attente partent après, avec la neuve.
    const refusal = await ratings.hold(() =>
      refused(browserApi.PUT("/api/auth/password", { body })),
    );
    if (refusal) {
      const field = fieldOf(refusal, NAMES);
      if (field) (field === "password" ? next : current).focus();
      else form.scrollIntoView();
      return refusal;
    }
    setChanged({ password: body.new_password });
    // Après `hold` : les notes n'attendent pas les codes.
    await receiving.run(body.new_password);
  });
  const field = fieldOf(refusal, NAMES);
  const error = refusal && errorText(refusal);

  return (
    <>
      {!changed && (
        <>
          <p>{t("about")}</p>
          {/* method="post" : envoyé avant que la page soit prête, le mot de passe n'ira pas dans
              l'adresse. */}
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
          </form>
        </>
      )}
      {/* Toujours là : un lecteur d'écran n'annonce que ce qui y change. */}
      <div role="status" className="flex flex-col gap-6">
        {changed && <Message>{t("changed")}</Message>}
        {changed && !codes && !receiving.refusal && <p>{recovery("waiting")}</p>}
      </div>
      {changed && "password" in changed && receiving.refusal && (
        <>
          <Message kind="error">{errorText(receiving.refusal)}</Message>
          <div>
            <Button onClick={() => receiving.run(changed.password)}>{recovery("showNew")}</Button>
          </div>
        </>
      )}
      {codes && (
        <>
          <div className="flex flex-col gap-2">
            <h2 ref={title} tabIndex={-1} className="text-xl">
              {recovery("new")}
            </h2>
            <p>{recovery("replaced")}</p>
          </div>
          <RecoveryCodes codes={codes} />
        </>
      )}
    </>
  );
}
