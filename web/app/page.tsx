import { useTranslations } from "next-intl";
import { Screen } from "@/components/screen";
import { ButtonLink } from "@/components/ui/button";
import { Message } from "@/components/ui/message";

export default function Home() {
  const app = useTranslations("App");
  const t = useTranslations("Home");

  return (
    <Screen title={app("name")}>
      <p className="text-lg">{app("description")}</p>
      <Message>{t("withoutAccount")}</Message>
      <div className="flex flex-wrap gap-3">
        <ButtonLink href="/decks/new">{t("create")}</ButtonLink>
        <ButtonLink href="/decks" variant="secondary" icon="decks">
          {t("decks")}
        </ButtonLink>
      </div>
    </Screen>
  );
}
