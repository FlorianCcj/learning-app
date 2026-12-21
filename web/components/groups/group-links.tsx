"use client";

import { useLocale, useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useRef, useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { ConfirmButton } from "@/components/ui/confirm";
import { CheckboxField, TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, refused } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useAction, useSend } from "@/lib/use-send";

type Links = components["schemas"]["GroupLinksAnswer"];

type Props = { groupId: string; found: Links; proposed: { days: number; uses: number } };

/** Un lien et son code à afficher en classe : limité en utilisations, en jours ou les deux,
 * avec ou sans validation, révocable (D-95, D-112). */
export function GroupLinks({ groupId, found, proposed }: Props) {
  const t = useTranslations("GroupLinks");
  const errors = useTranslations("Errors");
  const locale = useLocale();
  const router = useRouter();
  const most = useRef<HTMLInputElement>(null);
  const days = useRef<HTMLInputElement>(null);
  const [approval, setApproval] = useState(true);
  const [copied, setCopied] = useState<string>();
  const date = new Intl.DateTimeFormat(locale, { dateStyle: "long" });
  const numberOf = (field: HTMLInputElement | null) => {
    const typed = field?.value.trim() ?? "";
    return typed === "" ? null : Number(typed);
  };

  const { onSubmit, refusal } = useSend(async () => {
    const { refusal } = await attempt(
      browserApi.POST("/api/groups/{group_id}/links", {
        params: { path: { group_id: groupId } },
        body: {
          max_uses: numberOf(most.current),
          days: numberOf(days.current),
          needs_approval: approval,
        },
      }),
    );
    if (refusal) {
      (refusal.code === "group_link_days" ? days : most).current?.focus();
      return refusal;
    }
    router.refresh();
  });

  const answering = useAction(async (ids: string[], accept: boolean) => {
    const refusal = await refused(
      browserApi.POST("/api/join-requests/answer", { body: { ids, accept } }),
    );
    if (!refusal) router.refresh();
    return refusal;
  });

  async function copy(code: string) {
    await navigator.clipboard.writeText(`${window.location.origin}/join/${code}`);
    setCopied(code);
  }

  return (
    <section className="flex flex-col gap-3">
      <h2 className="text-xl">{t("title")}</h2>
      <p>{t("about")}</p>
      {found.requests.length > 0 && (
        <div className="flex flex-col gap-3">
          <h3 className="text-lg">{t("requests", { count: found.requests.length })}</h3>
          <ul className="flex flex-col gap-3">
            {found.requests.map((request) => (
              <li key={request.id}>
                <Card className="flex flex-wrap items-center justify-between gap-3">
                  <div className="flex min-w-0 flex-col gap-1 wrap-anywhere">
                    <span className="font-semibold">{`@${request.pseudonym}`}</span>
                    {request.name && <span className="text-sm">{request.name}</span>}
                  </div>
                  <div className="flex flex-wrap gap-3">
                    <Button
                      variant="secondary"
                      onClick={() => answering.run([request.id], true)}
                      aria-label={t("letInNamed", { name: `@${request.pseudonym}` })}
                    >
                      {t("letIn")}
                    </Button>
                    <Button
                      variant="ghost"
                      onClick={() => answering.run([request.id], false)}
                      aria-label={t("declineNamed", { name: `@${request.pseudonym}` })}
                    >
                      {t("decline")}
                    </Button>
                  </div>
                </Card>
              </li>
            ))}
          </ul>
          {found.requests.length > 1 && (
            <div>
              <Button
                onClick={() =>
                  answering.run(
                    found.requests.map(({ id }) => id),
                    true,
                  )
                }
              >
                {t("letAllIn")}
              </Button>
            </div>
          )}
          {answering.refusal && (
            <Message kind="error">
              {errors(answering.refusal.code, { limit: answering.refusal.limit })}
            </Message>
          )}
        </div>
      )}
      {found.links.length > 0 && (
        <ul className="flex flex-col gap-3">
          {found.links.map((link) => (
            <li key={link.id}>
              <Card className="flex flex-col gap-3">
                <div className="flex flex-col gap-1">
                  <span className="text-sm text-muted">{t("code")}</span>
                  <span className="font-head text-3xl tracking-widest">{link.code}</span>
                </div>
                <div className="flex flex-wrap items-center gap-2 text-sm">
                  <Badge>
                    {link.needs_approval ? t("withApproval") : t("withoutApproval")}
                  </Badge>
                  <span>
                    {[
                      link.expires_at &&
                        t("expires", { date: date.format(new Date(link.expires_at)) }),
                      link.max_uses === null
                        ? t("uses", { count: link.uses })
                        : t("usesOf", { count: link.uses, most: link.max_uses }),
                    ]
                      .filter(Boolean)
                      .join(" · ")}
                  </span>
                </div>
                <div className="flex flex-wrap gap-3">
                  <Button variant="secondary" onClick={() => copy(link.code)}>
                    {copied === link.code ? t("copied") : t("copy")}
                  </Button>
                  <ApprovalSwitch linkId={link.id} needsApproval={link.needs_approval} />
                  <ConfirmButton
                    label={t("revoke")}
                    onConfirm={async () => {
                      const refusal = await refused(
                        browserApi.DELETE("/api/group-links/{link_id}", {
                          params: { path: { link_id: link.id } },
                        }),
                      );
                      if (!refusal) router.refresh();
                      return refusal;
                    }}
                  >
                    {t("revokeWarning")}
                  </ConfirmButton>
                </div>
              </Card>
            </li>
          ))}
        </ul>
      )}
      <form onSubmit={onSubmit} noValidate className="flex flex-col items-start gap-3">
        <h3 className="text-lg">{t("create")}</h3>
        <TextField
          ref={most}
          label={t("maxUses")}
          hint={t("limitHint")}
          type="number"
          inputMode="numeric"
          min={1}
          defaultValue={proposed.uses}
          error={
            refusal &&
            refusal.code !== "group_link_days" &&
            errors(refusal.code, { limit: refusal.limit })
          }
        />
        <TextField
          ref={days}
          label={t("days")}
          hint={t("limitHint")}
          type="number"
          inputMode="numeric"
          min={1}
          defaultValue={proposed.days}
          error={
            refusal?.code === "group_link_days" &&
            errors(refusal.code, { limit: refusal.limit })
          }
        />
        <CheckboxField
          label={t("needsApproval")}
          checked={approval}
          onChange={({ target }) => setApproval(target.checked)}
        />
        <Button type="submit" variant="secondary">
          {t("create")}
        </Button>
      </form>
    </section>
  );
}

function ApprovalSwitch({ linkId, needsApproval }: { linkId: string; needsApproval: boolean }) {
  const t = useTranslations("GroupLinks");
  const router = useRouter();
  const { run } = useAction(async () => {
    const refusal = await refused(
      browserApi.PUT("/api/group-links/{link_id}/approval", {
        params: { path: { link_id: linkId } },
        body: { needs_approval: !needsApproval },
      }),
    );
    if (!refusal) router.refresh();
    return refusal;
  });
  return (
    <Button variant="ghost" onClick={run}>
      {needsApproval ? t("stopApproval") : t("startApproval")}
    </Button>
  );
}
