import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { redirect } from "next/navigation";
import { getInstance, getMe } from "@/app/decks/data";
import { Screen } from "@/components/screen";
import { ButtonLink } from "@/components/ui/button";
import { ProfileForm } from "./profile-form";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Profile"))("title") };
}

export default async function ProfilePage() {
  const [t, password, codes, nav, { profile }, instance] = await Promise.all([
    getTranslations("Profile"),
    getTranslations("Password"),
    getTranslations("RecoveryCodes"),
    getTranslations("Nav"),
    getMe(),
    getInstance(),
  ]);
  if (!profile) redirect("/me");

  return (
    <Screen title={t("title")} back={{ href: "/me", label: nav("me") }}>
      <p>{t("about")}</p>
      <ProfileForm profile={profile} maxChars={instance.pseudonym_max_chars} />
      {profile.has_password && instance.password_sign_in && (
        <section className="flex flex-col items-start gap-3">
          <h2 className="text-xl">{password("title")}</h2>
          <ButtonLink href="/me/profile/password" variant="secondary">
            {password("change")}
          </ButtonLink>
          <ButtonLink href="/me/profile/recovery-codes" variant="secondary">
            {codes("title")}
          </ButtonLink>
        </section>
      )}
    </Screen>
  );
}
