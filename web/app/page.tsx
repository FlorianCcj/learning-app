import { getTranslations } from "next-intl/server";
import { SignInLink } from "@/components/account/sign-in-link";
import { Screen } from "@/components/screen";
import { ButtonLink } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import { getMe } from "./decks/data";

export default async function Home() {
  const [app, t, { kind }] = await Promise.all([
    getTranslations("App"),
    getTranslations("Home"),
    getMe(),
  ]);
  const account = kind === "account";

  return (
    <Screen title={app("name")}>
      <p className="text-lg">{app("description")}</p>
      {!account && <Message>{t("withoutAccount")}</Message>}
      <div className="flex flex-wrap gap-3">
        <ButtonLink href="/decks/new">{t("create")}</ButtonLink>
        <ButtonLink href="/decks" variant="secondary" icon="decks">
          {t("decks")}
        </ButtonLink>
        {!account && <SignInLink variant="ghost" />}
      </div>
    </Screen>
  );
}
