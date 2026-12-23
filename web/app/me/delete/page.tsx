import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getDeletionPreview } from "@/app/decks/data";
import { Screen } from "@/components/screen";
import { DeleteForm } from "./delete-form";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Deletion"))("title") };
}

/** Une seule confirmation : ce qui sera transmis, à qui, et ce qui sera effacé (D-38, D-80). */
export default async function DeleteAccountPage() {
  const [t, nav, preview] = await Promise.all([
    getTranslations("Deletion"),
    getTranslations("Nav"),
    getDeletionPreview(),
  ]);
  return (
    <Screen title={t("title")} back={{ href: "/me", label: nav("me") }}>
      <p>{t("about", { days: preview.days })}</p>
      <DeleteForm objects={preview.objects} lastAdmin={preview.last_admin} />
    </Screen>
  );
}
