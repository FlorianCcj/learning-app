import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Screen } from "@/components/screen";
import { ButtonLink } from "@/components/ui/button";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Nav"))("me") };
}

/** Ce qui me concerne : les réglages pour l'instant (D-99). */
export default async function MePage() {
  const [nav, t] = await Promise.all([getTranslations("Nav"), getTranslations("Settings")]);
  return (
    <Screen title={nav("me")}>
      <div>
        <ButtonLink href="/me/settings" variant="secondary">
          {t("title")}
        </ButtonLink>
      </div>
    </Screen>
  );
}
