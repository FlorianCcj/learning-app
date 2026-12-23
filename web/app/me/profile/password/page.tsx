import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { redirect } from "next/navigation";
import { getInstance, getMe } from "@/app/decks/data";
import { Screen } from "@/components/screen";
import { PasswordForm } from "./password-form";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Password"))("change") };
}

export default async function PasswordPage() {
  const [t, profileTexts, { profile }, instance] = await Promise.all([
    getTranslations("Password"),
    getTranslations("Profile"),
    getMe(),
    getInstance(),
  ]);
  if (!profile) redirect("/me");
  if (!profile.has_password || !instance.password_sign_in) redirect("/me/profile");

  return (
    <Screen title={t("change")} back={{ href: "/me/profile", label: profileTexts("title") }}>
      <p>{t("about")}</p>
      <PasswordForm minChars={instance.password_min_chars} />
    </Screen>
  );
}
