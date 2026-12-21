import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getLabel } from "@/app/decks/data";
import { AccessScreen } from "@/components/access/access-screen";
import { folderName } from "@/components/labels/folder-name";
import { TakeOut } from "@/components/labels/take-out";
import { Card } from "@/components/ui/card";
import { Message } from "@/components/ui/message";

const MANAGERS = ["manage", "own", "create"];

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Access"))("title") };
}

/** Partager une étiquette en fait un dossier. Elle ne doit rien porter que je ne gère pas (D-39). */
export default async function LabelAccessPage({ params }: PageProps<"/labels/[id]/access">) {
  const { id } = await params;
  const [t, label] = await Promise.all([getTranslations("Folders"), getLabel(id)]);
  const unmanaged = label.shared
    ? []
    : [
        ...label.decks
          .filter((deck) => !MANAGERS.includes(deck.right))
          .map((deck) => ({ key: deck.id, item: { deckId: deck.id }, name: deck.name })),
        ...label.cards
          .filter((card) => !card.can_manage)
          .map((card) => ({ key: card.id, item: { cardId: card.id }, name: card.front })),
      ];

  return (
    <AccessScreen
      target={{ kind: "label", id }}
      page={`/labels/${id}/access`}
      back={{ href: `/labels/${id}`, label: folderName(t, label) }}
      canShare={unmanaged.length === 0}
      confirm={{ items: label.decks.length + label.cards.length }}
    >
      {!label.shared && <p>{t("becomes")}</p>}
      {unmanaged.length > 0 && (
        <>
          <Message kind="error">
            {t("unmanaged")} {t("takeOffFirst")}
          </Message>
          <ul className="flex flex-col gap-3">
            {unmanaged.map(({ key, item, name }) => (
              <li key={key}>
                <Card className="flex flex-wrap items-center justify-between gap-3 wrap-anywhere">
                  <span className="font-semibold">{name}</span>
                  <TakeOut labelId={id} item={item} name={name} tag />
                </Card>
              </li>
            ))}
          </ul>
        </>
      )}
    </AccessScreen>
  );
}
