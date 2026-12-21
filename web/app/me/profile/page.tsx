import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { redirect } from "next/navigation";
import { getInstance, getMe } from "@/app/decks/data";
import { Screen } from "@/components/screen";
import { ProfileForm } from "./profile-form";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Profile"))("title") };
}

export default async function ProfilePage() {
  const [t, nav, { profile }, instance] = await Promise.all([
    getTranslations("Profile"),
    getTranslations("Nav"),
    getMe(),
    getInstance(),
  ]);
  if (!profile) redirect("/me");

  return (
    <Screen title={t("title")} back={{ href: "/me", label: nav("me") }}>
      <p>{t("about")}</p>
      <ProfileForm profile={profile} maxChars={instance.pseudonym_max_chars} />
    </Screen>
  );
}
