import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getCardError } from "@/app/notifications/data";
import { Screen } from "@/components/screen";
import { Card } from "@/components/ui/card";
import { Markdown } from "@/components/ui/markdown";
import { Message } from "@/components/ui/message";
import { CloseError } from "./close-error";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("CardError"))("title") };
}

/** Un message reçu par ceux qui peuvent modifier la carte (D-106). */
export default async function CardErrorPage({ params }: PageProps<"/card-errors/[id]">) {
  const { id } = await params;
  const [t, notifications, error] = await Promise.all([
    getTranslations("CardError"),
    getTranslations("Notifications"),
    getCardError(id),
  ]);
  const author = error.author ? `@${error.author}` : notifications("someone");

  return (
    <Screen title={t("title")} back={{ href: "/notifications", label: notifications("title") }}>
      <div className="flex flex-col gap-2 wrap-anywhere">
        <p>{t("from", { author })}</p>
        <blockquote className="border-l-4 border-border-strong pl-4 whitespace-pre-wrap">
          {error.message}
        </blockquote>
      </div>
      <Card className="flex flex-col gap-2 wrap-anywhere">
        <div className="font-semibold">
          <Markdown>{error.front}</Markdown>
        </div>
        {error.back && <Markdown>{error.back}</Markdown>}
      </Card>
      {error.closed ? (
        <Message>{t("closed")}</Message>
      ) : (
        <CloseError errorId={id} cardId={error.card_id} />
      )}
    </Screen>
  );
}
