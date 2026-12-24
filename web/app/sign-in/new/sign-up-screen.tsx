"use client";

import { useTranslations } from "next-intl";
import { useState } from "react";
import { CodesScreen } from "@/components/account/codes-screen";
import { SignedInNotice } from "@/components/account/signed-in-notice";
import { Screen } from "@/components/screen";
import { ButtonLink } from "@/components/ui/button";
import type { components } from "@/lib/api/schema";
import { SignUpForm } from "./sign-up-form";

type Schemas = components["schemas"];
type Props = {
  instance: Schemas["Instance"];
  /** Avec un compte qui a un mot de passe, donc des codes à revoir. */
  signedIn: boolean;
  destination?: string;
};

/** Le compte, puis ses codes de secours à la place du formulaire (D-160). */
export function SignUpScreen({ instance, signedIn, destination }: Props) {
  const t = useTranslations("Account");
  const codes = useTranslations("RecoveryCodes");
  const [created, setCreated] = useState<Schemas["SignedInWithCodes"]>();
  const wanted = destination ? `?next=${encodeURIComponent(destination)}` : "";

  if (created) {
    return (
      <CodesScreen
        about={codes("created")}
        codes={created.recovery_codes}
        destination={created.destination}
      />
    );
  }
  return (
    <Screen title={t("signUp")} back={{ href: "/decks", label: t("withoutAccount") }}>
      {signedIn && <SignedInNotice />}
      <p>{t("whySignIn")}</p>
      <SignUpForm instance={instance} destination={destination} onCreated={setCreated} />
      <div className="flex flex-wrap items-center gap-x-3">
        <p>{t("haveAccount")}</p>
        <ButtonLink href={`/sign-in${wanted}`} variant="ghost">
          {t("signIn")}
        </ButtonLink>
      </div>
    </Screen>
  );
}
