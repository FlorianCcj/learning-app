"use client";

import { useTranslations } from "next-intl";
import { useState, type ReactNode } from "react";
import { CheckboxField, TextField } from "@/components/ui/field";

type Props = {
  /** Ce que le gestionnaire de mots de passe doit proposer. */
  autoComplete: "current-password" | "new-password";
  hint?: ReactNode;
  error?: ReactNode;
};

/** Un mot de passe, que l'on peut relire avant de l'envoyer. */
export function PasswordField(props: Props) {
  const t = useTranslations("Account");
  const [shown, setShown] = useState(false);
  return (
    <div className="flex flex-col gap-1">
      {/* Affiché, il ne doit être ni corrigé, ni envoyé à un correcteur en ligne. */}
      <TextField
        {...props}
        name="password"
        label={t("password")}
        type={shown ? "text" : "password"}
        autoCapitalize="none"
        autoCorrect="off"
        spellCheck={false}
      />
      <CheckboxField
        label={t("showPassword")}
        checked={shown}
        onChange={(event) => setShown(event.target.checked)}
      />
    </div>
  );
}
