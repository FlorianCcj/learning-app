import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getInstance } from "@/app/decks/data";
import { Screen } from "@/components/screen";
import { ButtonLink } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Message } from "@/components/ui/message";
import { SignInForm } from "./sign-in-form";

const ERRORS = ["sign_in_failed", "sign_in_expired", "email_not_verified"] as const;

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Account"))("signInTitle") };
}

export default async function SignInPage({ searchParams }: PageProps<"/sign-in">) {
  const { error, next } = await searchParams;
  const [t, codes, errors, withCode, nav, instance] = await Promise.all([
    getTranslations("Account"),
    getTranslations("RecoveryCodes"),
    getTranslations("Errors"),
    getTranslations("ErrorCode"),
    getTranslations("Nav"),
    getInstance(),
  ]);
  const known = ERRORS.find((code) => code === error);
  const destination = typeof next === "string" ? next : undefined;
  const wanted = destination ? `?next=${encodeURIComponent(destination)}` : "";
  const google = instance.google_sign_in ? "withGoogle" : instance.fake_sign_in && "withFakeGoogle";

  return (
    <Screen title={t("signInTitle")} back={{ href: "/decks", label: nav("decks") }}>
      {known && (
        <Message kind="error">
          {withCode("text", { text: errors(known, { limit: 0 }), code: known })}
        </Message>
      )}
      {instance.password_sign_in ? (
        <>
          <SignInForm destination={destination} />
          <div>
            <ButtonLink href={`/sign-in/recovery${wanted}`} variant="ghost">
              {codes("forgottenLink")}
            </ButtonLink>
          </div>
          <Card className="flex flex-col items-start gap-3">
            <p className="font-semibold">{t("noAccount")}</p>
            <p>{t("whySignIn")}</p>
            <ButtonLink href={`/sign-in/new${wanted}`} variant="secondary">
              {t("signUp")}
            </ButtonLink>
          </Card>
        </>
      ) : (
        <p>{t("whySignIn")}</p>
      )}
      {google && (
        <div>
          {/* Un lien ordinaire et non `Link` : Next.js chargerait l'adresse à l'avance, sans que
              personne ait cliqué. */}
          <a
            href={`/api/auth/start${wanted}`}
            className={`btn ${instance.google_sign_in ? "btn-primary" : "btn-ghost"}`}
          >
            {t(google)}
          </a>
        </div>
      )}
    </Screen>
  );
}
