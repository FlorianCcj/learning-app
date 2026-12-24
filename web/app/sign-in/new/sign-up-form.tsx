"use client";

import { useTranslations } from "next-intl";
import { PasswordField } from "@/components/account/password-field";
import { PseudonymField } from "@/components/account/profile-fields";
import { Button } from "@/components/ui/button";
import { CheckboxField, TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, fieldOf, unanswered, type Refusal } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useErrorText } from "@/lib/use-error-text";
import { useSend } from "@/lib/use-send";

const NAMES = ["age", "pseudonym", "email", "password"] as const;

/** Montre ce qu'il faut corriger : le champ, ou le haut du formulaire, où s'affiche le reste. */
function showRefusal(form: HTMLFormElement, refusal: Refusal) {
  const field = fieldOf(refusal, NAMES);
  if (field) (form.elements.namedItem(field) as HTMLInputElement).focus();
  else form.scrollIntoView();
}

type Props = {
  instance: components["schemas"]["Instance"];
  destination?: string;
  onCreated: (created: components["schemas"]["SignedInWithCodes"]) => void;
};

export function SignUpForm({ instance, destination, onCreated }: Props) {
  const t = useTranslations("Account");
  const errorText = useErrorText();
  const { onSubmit, refusal } = useSend(async ({ currentTarget: form }) => {
    const typed = new FormData(form);
    const { data, refusal } = await attempt(
      browserApi.POST("/api/auth/sign-up", {
        body: {
          age_declared: typed.has("age"),
          pseudonym: String(typed.get("pseudonym")),
          email: String(typed.get("email")),
          password: String(typed.get("password")),
          destination,
        },
      }),
    );
    if (refusal) {
      showRefusal(form, refusal);
      return unanswered(refusal, "sign_up_unanswered");
    }
    onCreated(data);
  });
  const field = fieldOf(refusal, NAMES);
  const error = refusal && errorText(refusal);

  return (
    // method="post" : envoyé avant que la page soit prête, le mot de passe n'ira pas dans l'adresse.
    <form onSubmit={onSubmit} method="post" noValidate className="flex flex-col gap-5">
      {error && !field && <Message kind="error">{error}</Message>}
      <div className="flex flex-col gap-2">
        {/* Vide au départ : la personne déclare elle-même son âge (D-89). */}
        <CheckboxField label={t("oldEnough", { age: instance.min_age })} name="age" />
        {field === "age" && <Message kind="error">{error}</Message>}
        <p className="text-sm text-muted">
          {t("whyAge", { age: instance.min_age })}{" "}
          <a
            href={instance.min_age_law_url}
            target="_blank"
            rel="noreferrer"
            className="underline"
            lang="fr"
          >
            {instance.min_age_law}
          </a>
        </p>
        <p className="text-sm text-muted">{t("noBirthDate")}</p>
      </div>
      <PseudonymField
        error={field === "pseudonym" && error}
        maxChars={instance.pseudonym_max_chars}
      />
      <TextField
        name="email"
        type="email"
        label={t("email")}
        hint={t("aboutEmail")}
        error={field === "email" && error}
        autoComplete="email"
      />
      <PasswordField
        autoComplete="new-password"
        hint={t("aboutPassword", { min: instance.password_min_chars })}
        error={field === "password" && error}
      />
      {/* Avant le bouton : la personne le lit avant de créer son compte (D-160). */}
      <Message kind="warning">{t("forgottenPassword")}</Message>
      <div>
        <Button type="submit">{t("create")}</Button>
      </div>
    </form>
  );
}
