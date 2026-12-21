import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { SignInLink } from "@/components/account/sign-in-link";
import { Screen } from "@/components/screen";
import { Message } from "@/components/ui/message";

const ERRORS = ["sign_in_failed", "sign_in_expired", "email_not_verified"] as const;

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Account"))("signInTitle") };
}

export default async function SignInPage({ searchParams }: PageProps<"/sign-in">) {
  const { error, next } = await searchParams;
  const [t, errors, withCode, nav] = await Promise.all([
    getTranslations("Account"),
    getTranslations("Errors"),
    getTranslations("ErrorCode"),
    getTranslations("Nav"),
  ]);
  const known = ERRORS.find((code) => code === error);

  return (
    <Screen title={t("signInTitle")} back={{ href: "/decks", label: nav("decks") }}>
      {known && (
        <Message kind="error">
          {withCode("text", { text: errors(known, { limit: 0 }), code: known })}
        </Message>
      )}
      <p>{t("whySignIn")}</p>
      <p>{t("whatGoogleGives")}</p>
      <div>
        <SignInLink destination={typeof next === "string" ? next : undefined} />
      </div>
    </Screen>
  );
}
