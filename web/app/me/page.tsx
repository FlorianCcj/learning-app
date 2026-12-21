import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getMe } from "@/app/decks/data";
import { SignInLink } from "@/components/account/sign-in-link";
import { Screen } from "@/components/screen";
import { ButtonDownload, ButtonLink } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { SignOut } from "./sign-out";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Nav"))("me") };
}

/** Ce qui me concerne : mon compte et les réglages pour l'instant (D-99). */
export default async function MePage() {
  const [
    nav,
    t,
    settings,
    profileTexts,
    groups,
    reports,
    moderation,
    exportTexts,
    transfer,
    deletion,
    { profile },
  ] = await Promise.all([
    getTranslations("Nav"),
    getTranslations("Account"),
    getTranslations("Settings"),
    getTranslations("Profile"),
    getTranslations("Groups"),
    getTranslations("Reports"),
    getTranslations("Moderation"),
    getTranslations("Export"),
    getTranslations("Transfer"),
    getTranslations("Deletion"),
    getMe(),
  ]);
  return (
    <Screen title={nav("me")}>
      {profile ? (
        <Card className="flex flex-col gap-1 wrap-anywhere">
          <span className="text-xl font-semibold">{`@${profile.pseudonym}`}</span>
          <span>{profile.email}</span>
          <span className="text-sm text-muted">{t("aboutEmail")}</span>
        </Card>
      ) : (
        <Card className="flex flex-col items-start gap-3">
          <p>{t("whySignIn")}</p>
          <SignInLink destination="/me" />
        </Card>
      )}
      <div className="flex flex-wrap gap-3">
        {profile && (
          <ButtonLink href="/me/profile" variant="secondary">
            {profileTexts("edit")}
          </ButtonLink>
        )}
        {profile && (
          <ButtonLink href="/me/groups" variant="secondary" icon="group">
            {groups("title")}
          </ButtonLink>
        )}
        {profile && (
          <ButtonLink href="/me/transfers" variant="secondary">
            {transfer("offers")}
          </ButtonLink>
        )}
        {profile && (
          <ButtonLink href="/me/reports" variant="secondary">
            {reports("title")}
          </ButtonLink>
        )}
        {profile?.admin && (
          <ButtonLink href="/moderation" variant="secondary">
            {moderation("title")}
          </ButtonLink>
        )}
        {profile && (
          <ButtonDownload href="/api/me/export">{exportTexts("myData")}</ButtonDownload>
        )}
        <ButtonLink href="/me/settings" variant="secondary">
          {settings("title")}
        </ButtonLink>
      </div>
      {profile && <SignOut />}
      {profile && (
        <div>
          <ButtonLink href="/me/delete" variant="ghost">
            {deletion("title")}
          </ButtonLink>
        </div>
      )}
    </Screen>
  );
}
