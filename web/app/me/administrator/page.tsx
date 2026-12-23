import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getMe } from "@/app/decks/data";
import { SignInLink } from "@/components/account/sign-in-link";
import { Screen } from "@/components/screen";
import { Card } from "@/components/ui/card";
import { AdministratorScreen } from "./administrator-screen";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Administrator"))("title") };
}

/** Pour la personne qui a installé l'app (D-161). Aucun lien n'y mène : l'adresse est dans
 * docs/deployment.md. La page est la même qu'un code soit configuré ou non. */
export default async function AdministratorPage() {
  const [t, nav, { profile }] = await Promise.all([
    getTranslations("Administrator"),
    getTranslations("Nav"),
    getMe(),
  ]);
  if (profile) return <AdministratorScreen pseudonym={profile.pseudonym} admin={profile.admin} />;

  return (
    <Screen title={t("title")} back={{ href: "/me", label: nav("me") }}>
      <Card className="flex flex-col items-start gap-3">
        <p>{t("accountNeeded")}</p>
        <SignInLink destination="/me/administrator" />
      </Card>
    </Screen>
  );
}
