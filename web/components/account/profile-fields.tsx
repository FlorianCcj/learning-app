"use client";

import { useTranslations } from "next-intl";
import type { ReactNode } from "react";
import { TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { fieldOf, type Refusal } from "@/lib/api/refusal";
import { useErrorText } from "@/lib/use-error-text";

const NAMES = ["pseudonym", "first_name", "last_name"] as const;

/** Le pseudonyme, et un nom facultatif : à la première connexion, puis dans « Moi ». */
export function readProfile(form: HTMLFormElement) {
  const data = new FormData(form);
  const valueOf = (name: (typeof NAMES)[number]) => String(data.get(name) ?? "");
  return {
    pseudonym: valueOf("pseudonym"),
    first_name: valueOf("first_name"),
    last_name: valueOf("last_name"),
  };
}

/** Place le curseur dans le champ à corriger. */
export function focusProfile(form: HTMLFormElement, refusal: Refusal) {
  const found = form.elements.namedItem(fieldOf(refusal, NAMES) ?? "");
  if (found instanceof HTMLInputElement) found.focus();
}

type PseudonymProps = { error?: ReactNode; maxChars: number; current?: string };

export function PseudonymField({ error, maxChars, current }: PseudonymProps) {
  const t = useTranslations("Account");
  return (
    <TextField
      name="pseudonym"
      label={t("pseudonym")}
      hint={t("aboutPseudonym", { limit: maxChars })}
      error={error}
      defaultValue={current}
      autoComplete="username"
      autoCapitalize="none"
      spellCheck={false}
    />
  );
}

type Props = {
  refusal: Refusal | undefined;
  maxChars: number;
  current?: { pseudonym: string; first_name: string | null; last_name: string | null };
};

export function ProfileFields({ refusal, maxChars, current }: Props) {
  const t = useTranslations("Account");
  const errorText = useErrorText();
  const field = fieldOf(refusal, NAMES);
  const error = refusal && errorText(refusal);

  return (
    <>
      {error && !field && <Message kind="error">{error}</Message>}
      <PseudonymField
        error={field === "pseudonym" && error}
        maxChars={maxChars}
        current={current?.pseudonym}
      />
      <TextField
        name="first_name"
        label={t("firstName")}
        hint={t("optional")}
        error={field === "first_name" && error}
        defaultValue={current?.first_name ?? undefined}
        autoComplete="given-name"
      />
      <TextField
        name="last_name"
        label={t("lastName")}
        hint={t("optional")}
        error={field === "last_name" && error}
        defaultValue={current?.last_name ?? undefined}
        autoComplete="family-name"
      />
    </>
  );
}
