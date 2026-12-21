"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useOptimistic, useRef, useTransition } from "react";
import { Button } from "@/components/ui/button";
import { ConfirmButton } from "@/components/ui/confirm";
import { CheckboxField, TextField } from "@/components/ui/field";
import { Menu } from "@/components/ui/menu";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import { useAction, useSend } from "@/lib/use-send";

/** Montrer son nom aux responsables, groupe par groupe, à tout moment (D-96). */
export function ShowName({ groupId, shown }: { groupId: string; shown: boolean }) {
  const t = useTranslations("Groups");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const [checked, setChecked] = useOptimistic(shown);
  const [, start] = useTransition();
  const { run, refusal } = useAction(async (value: boolean) => {
    const refusal = await refused(
      browserApi.PUT("/api/groups/{group_id}/show-name", {
        params: { path: { group_id: groupId } },
        body: { value },
      }),
    );
    if (!refusal) router.refresh();
    return refusal;
  });
  return (
    <div className="flex flex-col gap-1">
      <CheckboxField
        label={t("showNameHere")}
        checked={checked}
        onChange={({ target }) =>
          start(async () => {
            setChecked(target.checked);
            await run(target.checked);
          })
        }
      />
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
    </div>
  );
}

type Member = {
  membershipId: string;
  pseudonym: string;
  moderator: boolean;
  canAppoint: boolean;
  canRemove: boolean;
};

export function MemberActions({
  membershipId,
  pseudonym,
  moderator,
  canAppoint,
  canRemove,
}: Member) {
  const t = useTranslations("Groups");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const params = { path: { membership_id: membershipId } };
  const { run: appoint, refusal } = useAction(async () => {
    const refusal = await refused(
      browserApi.PUT("/api/memberships/{membership_id}/moderator", {
        params,
        body: { value: !moderator },
      }),
    );
    if (!refusal) router.refresh();
    return refusal;
  });
  return (
    <>
      {canAppoint && (
        <Button
          variant="secondary"
          onClick={appoint}
          aria-label={t(moderator ? "unappointNamed" : "appointNamed", {
            name: `@${pseudonym}`,
          })}
        >
          {moderator ? t("unappoint") : t("appoint")}
        </Button>
      )}
      {canRemove && (
        <ConfirmButton
          label={t("remove")}
          onConfirm={async () => {
            const refusal = await refused(
              browserApi.DELETE("/api/memberships/{membership_id}", { params }),
            );
            if (!refusal) router.refresh();
            return refusal;
          }}
        >
          {t("removeWarning", { name: `@${pseudonym}` })}
        </ConfirmButton>
      )}
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
    </>
  );
}

export function CancelInvitation({ invitationId }: { invitationId: string }) {
  const t = useTranslations("Groups");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const { run, refusal } = useAction(async () => {
    const refusal = await refused(
      browserApi.DELETE("/api/group-invitations/{invitation_id}", {
        params: { path: { invitation_id: invitationId } },
      }),
    );
    if (!refusal) router.refresh();
    return refusal;
  });
  return (
    <>
      <Button variant="ghost" onClick={run}>
        {t("cancelInvitation")}
      </Button>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
    </>
  );
}

type Actions = { groupId: string; name: string; isOwner: boolean };

/** Le propriétaire renomme ou supprime ; un membre peut partir. */
export function GroupActions({ groupId, name, isOwner }: Actions) {
  const t = useTranslations("Groups");
  const labels = useTranslations("Labels");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const newName = useRef<HTMLInputElement>(null);
  const params = { path: { group_id: groupId } };
  const { onSubmit, refusal } = useSend(async () => {
    const body = { name: newName.current?.value ?? "" };
    const refusal = await refused(browserApi.PUT("/api/groups/{group_id}", { params, body }));
    if (!refusal) router.refresh();
    return refusal;
  });

  if (!isOwner) {
    return (
      <div>
        <ConfirmButton
          label={t("leave")}
          onConfirm={async () => {
            const refusal = await refused(
              browserApi.DELETE("/api/groups/{group_id}/membership", { params }),
            );
            if (refusal) return refusal;
            router.replace("/me/groups");
            router.refresh();
          }}
        >
          {t("leaveWarning")}
        </ConfirmButton>
      </div>
    );
  }
  return (
    <Menu title={t("manage")}>
      <form onSubmit={onSubmit} noValidate className="flex flex-col items-start gap-3">
        <TextField
          ref={newName}
          label={labels("name")}
          defaultValue={name}
          error={refusal && errors(refusal.code, { limit: refusal.limit })}
          autoComplete="off"
        />
        <Button type="submit" variant="secondary">
          {labels("rename")}
        </Button>
      </form>
      <ConfirmButton
        label={t("delete")}
        onConfirm={async () => {
          const refusal = await refused(
            browserApi.DELETE("/api/groups/{group_id}", { params }),
          );
          if (refusal) return refusal;
          router.replace("/me/groups");
          router.refresh();
        }}
      >
        {t("deleteWarning")}
      </ConfirmButton>
    </Menu>
  );
}

/** Une déclaration, jamais vérifiée ni cochée d'avance ; les membres sont prévenus (D-108). */
export function Teaching({ groupId, teaching }: { groupId: string; teaching: boolean }) {
  return (
    <Toggle
      label="teaching"
      checked={teaching}
      send={(value) =>
        browserApi.PUT("/api/groups/{group_id}/teaching", {
          params: { path: { group_id: groupId } },
          body: { value },
        })
      }
    />
  );
}

/** Partagée par défaut ; l'élève l'arrête ou la reprend, groupe par groupe (D-115). */
export function SharingProgress({ groupId, sharing }: { groupId: string; sharing: boolean }) {
  return (
    <Toggle
      label="shareProgress"
      checked={sharing}
      send={(value) =>
        browserApi.PUT("/api/groups/{group_id}/progress-sharing", {
          params: { path: { group_id: groupId } },
          body: { value },
        })
      }
    />
  );
}

function Toggle({
  label,
  checked,
  send,
}: {
  label: "teaching" | "shareProgress";
  checked: boolean;
  send: (value: boolean) => Parameters<typeof refused>[0];
}) {
  const t = useTranslations("Tracking");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const [shown, setShown] = useOptimistic(checked);
  const [, start] = useTransition();
  const { run, refusal } = useAction(async (value: boolean) => {
    const refusal = await refused(send(value));
    if (!refusal) router.refresh();
    return refusal;
  });
  return (
    <div className="flex flex-col gap-1">
      <CheckboxField
        label={t(label)}
        checked={shown}
        onChange={({ target }) =>
          start(async () => {
            setShown(target.checked);
            await run(target.checked);
          })
        }
      />
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
    </div>
  );
}
