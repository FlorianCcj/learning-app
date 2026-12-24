import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Screen } from "@/components/screen";
import { DeckForm } from "./deck-form";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("NewDeck"))("title") };
}

export default async function NewDeckPage() {
  const t = await getTranslations("NewDeck");

  return (
    <Screen title={t("title")}>
      <DeckForm />
    </Screen>
  );
}
