import type { Metadata } from "next";
import Link from "next/link";
import { getTranslations } from "next-intl/server";
import { getGroupInvitations, getGroups, getMe } from "@/app/decks/data";
import { SignInLink } from "@/components/account/sign-in-link";
import { InvitationAnswer } from "@/components/groups/invitation-answer";
import { Screen } from "@/components/screen";
import { ButtonLink } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Icon } from "@/components/ui/icon";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Groups"))("title") };
}

/** Mes groupes, et les invitations à y répondre, même si leur notification est coupée (CA-83). */
export default async function MyGroupsPage() {
  const [t, nav, { kind }] = await Promise.all([
    getTranslations("Groups"),
    getTranslations("Nav"),
    getMe(),
  ]);
  if (kind !== "account") {
    return (
      <Screen title={t("title")} back={{ href: "/me", label: nav("me") }}>
        <p>{t("accountNeeded")}</p>
        <div>
          <SignInLink destination="/me/groups" />
        </div>
      </Screen>
    );
  }
  const [invitations, groups] = await Promise.all([getGroupInvitations(), getGroups()]);
  return (
    <Screen title={t("title")} back={{ href: "/me", label: nav("me") }}>
      <p>{t("about")}</p>
      {invitations.length > 0 && (
        <section className="flex flex-col gap-3">
          <h2 className="text-xl">{t("invitations")}</h2>
          <ul className="flex flex-col gap-3">
            {invitations.map((invitation) => (
              <li key={invitation.id}>
                <Card className="flex flex-col gap-3 wrap-anywhere">
                  <p className="font-semibold">
                    {t("invitedTo", {
                      name: invitation.group_name,
                      by: invitation.invited_by ? `@${invitation.invited_by}` : t("someone"),
                    })}
                  </p>
                  <InvitationAnswer
                    trackedBy={invitation.tracked_by}
                    invitationId={invitation.id}
                    groupId={invitation.group_id}
                  />
                </Card>
              </li>
            ))}
          </ul>
        </section>
      )}
      <section className="flex flex-col gap-3">
        <h2 className="text-xl">{t("mine")}</h2>
        {groups.length === 0 ? (
          <p>{t("none")}</p>
        ) : (
          <ul className="flex flex-col gap-3">
            {groups.map((group) => (
              <li key={group.id}>
                <Card className="flex flex-col gap-1">
                  <Link
                    href={`/groups/${group.id}`}
                    className="inline-flex items-center gap-2 font-semibold underline wrap-anywhere"
                  >
                    <Icon name="group" />
                    {group.name}
                  </Link>
                  <span className="text-sm text-muted">
                    {[
                      t(`roles.${group.role}`),
                      t("members", { count: group.member_count }),
                    ].join(" · ")}
                  </span>
                </Card>
              </li>
            ))}
          </ul>
        )}
        <div className="flex flex-wrap gap-3">
          <ButtonLink href="/groups/new" icon="group">
            {t("new")}
          </ButtonLink>
          <ButtonLink href="/join" variant="secondary">
            {t("enterWithCode")}
          </ButtonLink>
        </div>
      </section>
    </Screen>
  );
}
