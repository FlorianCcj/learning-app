import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { notFound } from "next/navigation";
import { getInstance } from "@/app/decks/data";
import { Screen } from "@/components/screen";
import { ButtonLink } from "@/components/ui/button";
import { SignUpForm } from "./sign-up-form";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Account"))("signUp") };
}

/** Un seul écran : rien n'est gardé avant que le compte soit créé (D-89, D-159). */
export default async function SignUpPage({ searchParams }: PageProps<"/sign-in/new">) {
  const [{ next }, t, instance] = await Promise.all([
    searchParams,
    getTranslations("Account"),
    getInstance(),
  ]);
  if (!instance.password_sign_in) notFound();
  const destination = typeof next === "string" ? next : undefined;
  const wanted = destination ? `?next=${encodeURIComponent(destination)}` : "";

  return (
    <Screen title={t("signUp")} back={{ href: "/decks", label: t("withoutAccount") }}>
      <p>{t("whySignIn")}</p>
      <SignUpForm instance={instance} destination={destination} />
      <div className="flex flex-wrap items-center gap-x-3">
        <p>{t("haveAccount")}</p>
        <ButtonLink href={`/sign-in${wanted}`} variant="ghost">
          {t("signIn")}
        </ButtonLink>
      </div>
    </Screen>
  );
}
