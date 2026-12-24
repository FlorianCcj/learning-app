"use client";

import { useTranslations } from "next-intl";
import { useEffect, useRef, useState, type Ref } from "react";
import { PasswordField } from "@/components/account/password-field";
import { RecoveryCodes } from "@/components/account/recovery-codes";
import { Screen } from "@/components/screen";
import { Button } from "@/components/ui/button";
import { ConfirmButton } from "@/components/ui/confirm";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, fieldOf, unanswered, type Refusal } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useErrorText } from "@/lib/use-error-text";
import { useAction, useSend } from "@/lib/use-send";

const NAMES = ["current_password"] as const;

type Found = components["schemas"]["RecoveryCodesAnswer"] & {
  /** Il sert encore pour en demander d'autres. Gardé ici seulement, jusqu'à ce qu'on parte. */
  password: string;
  /** Ils remplacent ceux d'avant. */
  replaced?: boolean;
};

/** Le mot de passe d'abord, puis les codes, ou de quoi en demander (D-160). */
export function AccountCodes() {
  const t = useTranslations("RecoveryCodes");
  const profile = useTranslations("Profile");
  const title = useRef<HTMLHeadingElement>(null);
  const form = useRef<HTMLFormElement>(null);
  const [found, setFound] = useState<Found>();
  const [lost, setLost] = useState<Refusal>();

  // L'écran change sans changer d'adresse : sans cela, le clavier perdrait sa place.
  useEffect(() => {
    if (found) title.current?.focus();
    else if (lost) {
      const field = fieldOf(lost, NAMES);
      if (field) (form.current?.elements.namedItem(field) as HTMLInputElement).focus();
      else title.current?.focus();
    }
  }, [found, lost]);

  async function renew({ state, password }: Found) {
    const { data, refusal } = await attempt(
      browserApi.PUT("/api/auth/recovery-codes", { body: { current_password: password } }),
    );
    if (refusal) {
      // Les codes affichés ne sont peut-être plus bons : on les retire.
      setLost(unanswered(refusal, "renewal_unanswered"));
      setFound(undefined);
    } else {
      setFound({ ...data, password, replaced: state !== "none" });
    }
    return undefined;
  }

  return (
    <Screen
      title={t("title")}
      titleRef={title}
      back={{ href: "/me/profile", label: profile("title") }}
    >
      {found ? (
        // Une nouvelle série repart de zéro : ni fenêtre ouverte, ni « Codes copiés ».
        <Codes key={found.recovery_codes[0]} found={found} onRenew={() => renew(found)} />
      ) : (
        <>
          <p>{t("aboutSee")}</p>
          <PasswordAgain ref={form} lost={lost} onFound={setFound} />
        </>
      )}
    </Screen>
  );
}

type AgainProps = {
  ref: Ref<HTMLFormElement>;
  /** Ce qui a ramené ici. */
  lost?: Refusal;
  onFound: (found: Found) => void;
};

function PasswordAgain({ ref, lost, onFound }: AgainProps) {
  const t = useTranslations("RecoveryCodes");
  const password = useTranslations("Password");
  const errorText = useErrorText();
  const { onSubmit, refusal = lost } = useSend(async ({ currentTarget: form }) => {
    const typed = form.elements.namedItem("current_password") as HTMLInputElement;
    const body = { current_password: typed.value };
    const { data, refusal } = await attempt(browserApi.POST("/api/auth/recovery-codes", { body }));
    if (refusal) {
      if (fieldOf(refusal, NAMES)) typed.focus();
      else form.scrollIntoView();
      return refusal;
    }
    onFound({ ...data, password: body.current_password });
  });
  const field = fieldOf(refusal, NAMES);
  const error = refusal && errorText(refusal);

  return (
    // method="post" : envoyé avant que la page soit prête, le mot de passe n'ira pas dans l'adresse.
    <form ref={ref} onSubmit={onSubmit} method="post" noValidate className="flex flex-col gap-5">
      {error && !field && <Message kind="error">{error}</Message>}
      <PasswordField
        name="current_password"
        label={password("current")}
        showLabel={password("showCurrent")}
        autoComplete="current-password"
        error={field && error}
      />
      <div>
        <Button type="submit">{t("see")}</Button>
      </div>
    </form>
  );
}

function Codes({ found, onRenew }: { found: Found; onRenew: () => Promise<undefined> }) {
  const t = useTranslations("RecoveryCodes");
  const { run: ask } = useAction(onRenew);

  if (found.state === "ready") {
    return (
      <>
        {found.replaced && <Message>{t("renewed")}</Message>}
        <RecoveryCodes codes={found.recovery_codes} />
        <div>
          <ConfirmButton label={t("renew")} variant="secondary" onConfirm={onRenew}>
            {t("renewWarning")}
          </ConfirmButton>
        </div>
      </>
    );
  }
  // Rien à perdre, donc rien à confirmer.
  const none = found.state === "none";
  return (
    <>
      <Message kind={none ? "note" : "warning"}>{none ? t("none") : t("unreadable")}</Message>
      {none && <p>{t("about")}</p>}
      <div>
        <Button onClick={ask}>{none ? t("ask") : t("renew")}</Button>
      </div>
    </>
  );
}
