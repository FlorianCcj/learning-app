import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getDeck, getInstance, getPublication } from "@/app/decks/data";
import { Screen } from "@/components/screen";
import { PublishForm } from "./publish-form";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Publish"))("title") };
}

/** Publier, changer les étiquettes publiques, repasser en privé : qui gère le deck (D-71, D-72). */
export default async function PublishPage({ params }: PageProps<"/decks/[id]/publish">) {
  const { id } = await params;
  const [t, deck, publication, instance] = await Promise.all([
    getTranslations("Publish"),
    getDeck(id),
    getPublication(id),
    getInstance(),
  ]);
  return (
    <Screen title={t("title")} back={{ href: `/decks/${id}`, label: deck.name }}>
      <PublishForm
        deckId={id}
        publication={publication}
        graceDays={instance.deck_private_grace_days}
        tagsMax={instance.public_tags_max}
      />
    </Screen>
  );
}
