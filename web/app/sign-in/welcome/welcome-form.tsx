"use client";

import { useTranslations } from "next-intl";
import { useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { CheckboxField, TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, fieldOf } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useSend } from "@/lib/use-send";

type Props = { pending: components["schemas"]["Pending"]; maxChars: number };

export function WelcomeForm({ pending, maxChars }: Props) {
  const t = useTranslations("Account");
  const errors = useTranslations("Errors");
  const [oldEnough, setOldEnough] = useState(false);
  const pseudonym = useRef<HTMLInputElement>(null);
  const firstName = useRef<HTMLInputElement>(null);
  const lastName = useRef<HTMLInputElement>(null);

  const { onSubmit, refusal } = useSend(async () => {
    const { data, refusal } = await attempt(
      browserApi.POST("/api/auth/account", {
        body: {
          age_declared: oldEnough,
          pseudonym: pseudonym.current?.value ?? "",
          first_name: firstName.current?.value ?? "",
          last_name: lastName.current?.value ?? "",
        },
      }),
    );
    if (refusal) {
      const field = fieldOf(refusal, ["pseudonym", "first_name", "last_name"]);
      ({ pseudonym, first_name: firstName, last_name: lastName })[field ?? "pseudonym"].current?.focus();
      return refusal;
    }
    window.location.assign(data.destination);
  });

  const field = fieldOf(refusal, ["pseudonym", "first_name", "last_name"]);
  const error = refusal && errors(refusal.code, { limit: refusal.limit });

  return (
    <form onSubmit={onSubmit} noValidate className="flex flex-col gap-5">
      {error && !field && <Message kind="error">{error}</Message>}
      <div className="flex flex-col gap-2">
        {/* Vide au départ : la personne déclare elle-même son âge (D-89). */}
        <CheckboxField
          label={t("oldEnough", { age: pending.min_age })}
          checked={oldEnough}
          onChange={({ target }) => setOldEnough(target.checked)}
        />
        <p className="text-sm text-muted">
          {t("whyAge", { age: pending.min_age })}{" "}
          <a
            href={pending.min_age_law_url}
            target="_blank"
            rel="noreferrer"
            className="underline"
            lang="fr"
          >
            {pending.min_age_law}
          </a>
        </p>
        <p className="text-sm text-muted">{t("noBirthDate")}</p>
      </div>
      <TextField
        ref={pseudonym}
        label={t("pseudonym")}
        hint={t("aboutPseudonym", { limit: maxChars })}
        error={field === "pseudonym" && error}
        autoComplete="username"
        autoCapitalize="none"
        spellCheck={false}
      />
      <p>
        <span className="font-semibold">{t("email")}</span>
        <br />
        {pending.email}
        <br />
        <span className="text-sm text-muted">{t("aboutEmail")}</span>
      </p>
      <TextField
        ref={firstName}
        label={t("firstName")}
        hint={t("optional")}
        error={field === "first_name" && error}
        autoComplete="given-name"
      />
      <TextField
        ref={lastName}
        label={t("lastName")}
        hint={t("optional")}
        error={field === "last_name" && error}
        autoComplete="family-name"
      />
      <div>
        <Button type="submit">{t("create")}</Button>
      </div>
    </form>
  );
}
