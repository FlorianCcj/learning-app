import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import Link from "next/link";
import { Screen } from "@/components/screen";
import { Card } from "@/components/ui/card";
import { CancelDeletion } from "../cancel-deletion";
import { getTrash } from "../data";
import { CopyDeck } from "../[id]/copy-deck";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Trash"))("title") };
}

/** Mes decks supprimés en différé, et mes cartes d'un deck que quelqu'un a supprimé (D-56). */
export default async function TrashPage() {
  const [t, decks, found] = await Promise.all([
    getTranslations("Trash"),
    getTranslations("Decks"),
    getTrash(),
  ]);
  return (
    <Screen title={t("title")} back={{ href: "/decks", label: decks("title") }}>
      <p>{t("about")}</p>
      {found.length === 0 && <p>{t("none")}</p>}
      <ul className="flex flex-col gap-3">
        {found.map(({ id, name, kept, card_count, erased_in_days }) => (
          <li key={id}>
            <Card className="flex flex-col items-start gap-2">
              <Link href={`/decks/${id}`} className="font-semibold underline wrap-anywhere">
                {kept ? t("kept", { name }) : name}
              </Link>
              <span className="text-sm text-muted">
                {[
                  decks("count", { count: card_count }),
                  t("left", { days: erased_in_days ?? 0 }),
                ].join(" · ")}
              </span>
              <p>{kept ? t("aboutKept") : t("aboutCancel")}</p>
              {kept ? <CopyDeck deckId={id} /> : <CancelDeletion deckId={id} />}
            </Card>
          </li>
        ))}
      </ul>
    </Screen>
  );
}
