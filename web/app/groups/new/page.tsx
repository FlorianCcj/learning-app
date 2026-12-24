import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getInstance } from "@/app/decks/data";
import { InviteesForm } from "@/components/groups/invitees-form";
import { Screen } from "@/components/screen";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Groups"))("new") };
}

/** Un nom et les personnes à inviter ; le lien se crée ensuite, depuis la page du groupe (CA-82). */
export default async function NewGroupPage() {
  const [t, instance] = await Promise.all([getTranslations("Groups"), getInstance()]);
  return (
    <Screen title={t("new")} back={{ href: "/me/groups", label: t("title") }}>
      <p>{t("newAbout")}</p>
      <InviteesForm byAddress={instance.share_by_address} />
    </Screen>
  );
}
