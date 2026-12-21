import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getDeck, getMe } from "@/app/decks/data";
import { AccessPanel } from "@/components/access/access-panel";
import { SignInLink } from "@/components/account/sign-in-link";
import { Screen } from "@/components/screen";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Access"))("title") };
}

export default async function DeckAccessPage({ params }: PageProps<"/decks/[id]/access">) {
  const { id } = await params;
  const [t, errors, deck, { kind }] = await Promise.all([
    getTranslations("Access"),
    getTranslations("Errors"),
    getDeck(id),
    getMe(),
  ]);

  return (
    <Screen title={t("title")} back={{ href: `/decks/${id}`, label: deck.name }}>
      {kind === "account" ? (
        <AccessPanel target={{ kind: "deck", id }} />
      ) : (
        <>
          <p>{errors("account_required", { limit: 0 })}</p>
          <div>
            <SignInLink destination={`/decks/${id}/access`} />
          </div>
        </>
      )}
    </Screen>
  );
}
