import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Screen } from "@/components/screen";
import { OpenLink } from "./open-link";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("ReadingLinks"))("title") };
}

/** Un lien de lecture, ouvert avec ou sans compte (CA-68). */
export default async function ReadingLinkPage({ params }: PageProps<"/r/[token]">) {
  const [{ token }, t] = await Promise.all([params, getTranslations("ReadingLinks")]);
  return (
    <Screen title={t("title")}>
      <OpenLink token={token} />
    </Screen>
  );
}
