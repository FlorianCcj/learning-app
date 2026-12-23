import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { getGroup, getGroupLinks, getInstance, getMyLine } from "@/app/decks/data";
import { StudentLine } from "@/components/groups/tracking-parts";
import { ButtonLink } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import { GroupLinks } from "@/components/groups/group-links";
import { InvitationAnswer } from "@/components/groups/invitation-answer";
import { InviteesForm } from "@/components/groups/invitees-form";
import { Screen } from "@/components/screen";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import {
  CancelInvitation,
  GroupActions,
  MemberActions,
  SharingProgress,
  ShowName,
  Teaching,
} from "./group-actions";

export async function generateMetadata({
  params,
}: PageProps<"/groups/[id]">): Promise<Metadata> {
  return { title: (await getGroup((await params).id)).name };
}

/** Un groupe : les responsables gèrent les membres ; un membre ne voit que ce qui le concerne. */
export default async function GroupPage({ params }: PageProps<"/groups/[id]">) {
  const { id } = await params;
  const [t, tracking, group] = await Promise.all([
    getTranslations("Groups"),
    getTranslations("Tracking"),
    getGroup(id),
  ]);
  const member = group.role === "member" || group.role === "moderator";
  const tracked = group.tracked_by.length > 0;
  const teacher = group.role === "owner" && group.tracked_by.includes(group.owner);
  const myLine = member && tracked ? await getMyLine(id) : null;
  const trackedBy = group.tracked_by.map((name) => `@${name}`).join(", ");
  const responsible = group.role === "owner" || group.role === "moderator";
  const [links, instance] = responsible
    ? await Promise.all([getGroupLinks(id), getInstance()])
    : [undefined, undefined];

  return (
    <Screen title={group.name} back={{ href: "/me/groups", label: t("title") }}>
      <div className="flex flex-wrap items-center gap-3">
        <Badge icon="group">{t(`roles.${group.role}`)}</Badge>
        <span className="text-sm text-muted">
          {[
            t("ownedBy", { owner: `@${group.owner}` }),
            t("members", { count: group.member_count }),
          ].join(" · ")}
        </span>
      </div>
      {tracked && group.role !== "owner" && (
        <Message>{tracking("visibleTo", { names: trackedBy })}</Message>
      )}
      {group.role === "owner" && (
        <section className="flex flex-col gap-3">
          <h2 className="text-xl">{tracking("title")}</h2>
          <p className="text-sm text-muted">{tracking("teachingHint")}</p>
          <Teaching groupId={id} teaching={teacher} />
          {teacher && (
            <div>
              <ButtonLink href={`/groups/${id}/tracking`} variant="secondary">
                {tracking("open")}
              </ButtonLink>
            </div>
          )}
        </section>
      )}
      {member && tracked && group.sharing_progress !== null && (
        <section className="flex flex-col gap-3">
          <h2 className="text-xl">{tracking("myProgress")}</h2>
          <SharingProgress groupId={id} sharing={group.sharing_progress} />
          {myLine && (
            <Card className="flex flex-col gap-2">
              <p className="text-sm text-muted">{tracking("asSeen")}</p>
              <StudentLine line={myLine} />
            </Card>
          )}
        </section>
      )}
      {group.role === "invited" && group.invitation_id && (
        <Card className="flex flex-col gap-3">
          <p className="font-semibold">{t("invitedHere")}</p>
          <InvitationAnswer
            invitationId={group.invitation_id}
            groupId={id}
            trackedBy={group.tracked_by}
          />
        </Card>
      )}
      {(group.role === "member" || group.role === "moderator") && group.show_name !== null && (
        <ShowName groupId={id} shown={group.show_name} />
      )}
      {responsible && (
        <>
          <section className="flex flex-col gap-3">
            <h2 className="text-xl">{t("inviteTitle")}</h2>
            {instance && <InviteesForm groupId={id} byAddress={instance.share_by_address} />}
          </section>
          {links && instance && (
            <GroupLinks
              groupId={id}
              found={links}
              proposed={{ days: instance.invite_link_days, uses: instance.invite_link_uses }}
            />
          )}
          <section className="flex flex-col gap-3">
            <h2 className="text-xl">{t("membersTitle")}</h2>
            {group.members.length === 0 ? (
              <p>{t("noMember")}</p>
            ) : (
              <ul className="flex flex-col gap-3">
                {group.members.map((member) => (
                  <li key={member.id}>
                    <Card className="flex flex-wrap items-center justify-between gap-3">
                      <div className="flex min-w-0 flex-col gap-1 wrap-anywhere">
                        <span className="font-semibold">{`@${member.pseudonym}`}</span>
                        {member.name && <span className="text-sm">{member.name}</span>}
                      </div>
                      <div className="flex flex-wrap items-center gap-3">
                        {member.moderator && <Badge>{t("roles.moderator")}</Badge>}
                        {!member.is_me && (
                          <MemberActions
                            membershipId={member.id}
                            pseudonym={member.pseudonym}
                            moderator={member.moderator}
                            canAppoint={group.role === "owner"}
                            canRemove={group.role === "owner" || !member.moderator}
                          />
                        )}
                      </div>
                    </Card>
                  </li>
                ))}
              </ul>
            )}
          </section>
          {group.invitations.length > 0 && (
            <section className="flex flex-col gap-3">
              <h2 className="text-xl">{t("invitations")}</h2>
              <ul className="flex flex-col gap-3">
                {group.invitations.map((invitation) => (
                  <li key={invitation.id}>
                    <Card className="flex flex-wrap items-center justify-between gap-3">
                      <span className="wrap-anywhere">
                        {invitation.to
                          ? invitation.to.includes("@")
                            ? invitation.to
                            : `@${invitation.to}`
                          : t("hiddenInvitation")}
                      </span>
                      <div className="flex flex-wrap items-center gap-3">
                        <Badge>{t(`states.${invitation.state}`)}</Badge>
                        {invitation.state === "waiting" && (
                          <CancelInvitation invitationId={invitation.id} />
                        )}
                      </div>
                    </Card>
                  </li>
                ))}
              </ul>
            </section>
          )}
        </>
      )}
      {group.role !== "invited" && (
        <GroupActions groupId={id} name={group.name} isOwner={group.role === "owner"} />
      )}
    </Screen>
  );
}
