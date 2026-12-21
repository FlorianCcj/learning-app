import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { notFound } from "next/navigation";
import { getInstance } from "@/app/decks/data";
import { Screen } from "@/components/screen";
import { MockForm } from "./mock-form";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Account"))("mockTitle") };
}

/** Le faux Google : pour essayer l'app sans réseau, jamais en production (D-85). */
export default async function MockPage() {
  const { fake_sign_in } = await getInstance();
  if (!fake_sign_in) notFound();
  const t = await getTranslations("Account");

  return (
    <Screen title={t("mockTitle")} back={{ href: "/sign-in", label: t("signInTitle") }}>
      <p>{t("aboutMock")}</p>
      <MockForm />
    </Screen>
  );
}
