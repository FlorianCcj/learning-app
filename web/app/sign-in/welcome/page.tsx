import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { redirect } from "next/navigation";
import { getInstance } from "@/app/decks/data";
import { Screen } from "@/components/screen";
import { personApi } from "@/lib/api/person";
import { WelcomeForm } from "./welcome-form";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Account"))("welcome") };
}

/** Première connexion : l'âge, puis le pseudonyme. Rien n'est enregistré avant (D-89). */
export default async function WelcomePage() {
  const { data, response } = await (await personApi()).GET("/api/auth/pending");
  if (response.status === 404) redirect("/sign-in?error=sign_in_expired");
  if (!data) throw new Error(`GET /api/auth/pending: ${response.status}`);
  const [t, instance] = await Promise.all([getTranslations("Account"), getInstance()]);

  return (
    <Screen title={t("welcome")} back={{ href: "/decks", label: t("withoutAccount") }}>
      <WelcomeForm pending={data} maxChars={instance.pseudonym_max_chars} />
    </Screen>
  );
}
