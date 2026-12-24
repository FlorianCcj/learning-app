import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { notFound } from "next/navigation";
import { getInstance, getMe } from "@/app/decks/data";
import { SignUpScreen } from "./sign-up-screen";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Account"))("signUp") };
}

/** Un seul écran : rien n'est gardé avant que le compte soit créé (D-89, D-159). */
export default async function SignUpPage({ searchParams }: PageProps<"/sign-in/new">) {
  const [{ next }, instance, { profile }] = await Promise.all([
    searchParams,
    getInstance(),
    getMe(),
  ]);
  if (!instance.password_sign_in) notFound();

  return (
    <SignUpScreen
      instance={instance}
      signedIn={profile?.has_password === true}
      destination={typeof next === "string" ? next : undefined}
    />
  );
}
