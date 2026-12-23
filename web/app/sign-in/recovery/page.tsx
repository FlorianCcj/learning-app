import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { notFound } from "next/navigation";
import { getInstance } from "@/app/decks/data";
import { RecoveryScreen } from "./recovery-screen";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("RecoveryCodes"))("forgotten") };
}

export default async function RecoveryPage({ searchParams }: PageProps<"/sign-in/recovery">) {
  const [{ next }, instance] = await Promise.all([searchParams, getInstance()]);
  if (!instance.password_sign_in) notFound();

  return (
    <RecoveryScreen
      minChars={instance.password_min_chars}
      destination={typeof next === "string" ? next : undefined}
    />
  );
}
