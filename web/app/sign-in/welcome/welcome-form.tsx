"use client";

import { useTranslations } from "next-intl";
import { useState } from "react";
import { focusProfile, ProfileFields, readProfile } from "@/components/account/profile-fields";
import { Button } from "@/components/ui/button";
import { CheckboxField } from "@/components/ui/field";
import { browserApi } from "@/lib/api/browser";
import { attempt } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useSend } from "@/lib/use-send";

type Props = { pending: components["schemas"]["Pending"]; maxChars: number };

export function WelcomeForm({ pending, maxChars }: Props) {
  const t = useTranslations("Account");
  const [oldEnough, setOldEnough] = useState(false);

  const { onSubmit, refusal } = useSend(async ({ currentTarget: form }) => {
    const { data, refusal } = await attempt(
      browserApi.POST("/api/auth/account", {
        body: { age_declared: oldEnough, ...readProfile(form) },
      }),
    );
    if (refusal) {
      focusProfile(form, refusal);
      return refusal;
    }
    window.location.assign(data.destination);
  });

  return (
    <form onSubmit={onSubmit} noValidate className="flex flex-col gap-5">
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
      <p>
        <span className="font-semibold">{t("email")}</span>
        <br />
        {pending.email}
        <br />
        <span className="text-sm text-muted">{t("aboutEmail")}</span>
      </p>
      <ProfileFields refusal={refusal} maxChars={maxChars} />
      <div>
        <Button type="submit">{t("create")}</Button>
      </div>
    </form>
  );
}
