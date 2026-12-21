import { getTranslations } from "next-intl/server";
import { getMe } from "@/app/decks/data";
import { SignInLink } from "@/components/account/sign-in-link";
import { JoinForm } from "@/components/groups/join-form";
import { Screen } from "@/components/screen";

/** Entrer dans un groupe avec un code affiché en classe, ou un lien reçu. */
export async function JoinPage({ code }: { code?: string }) {
  const [t, { kind }] = await Promise.all([getTranslations("Join"), getMe()]);
  return (
    <Screen title={t("title")}>
      <p>{t("about")}</p>
      {kind === "account" ? (
        <JoinForm initial={code} />
      ) : (
        <>
          <p>{t("accountNeeded")}</p>
          <div>
            <SignInLink destination={code ? `/join/${code}` : "/join"} />
          </div>
        </>
      )}
    </Screen>
  );
}
