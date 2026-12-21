"use client";

import { useLocale, useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { ConfirmButton } from "@/components/ui/confirm";
import { TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, refused } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useSend } from "@/lib/use-send";
import type { Target } from "./types";

type Link = components["schemas"]["LinkAnswer"];

/** Un lien que l'on peut donner à qui n'a pas de compte : limité, et révocable (D-97). */
type Props = { target: Target; links: Link[]; proposed: { days: number; uses: number } };

export function ReadingLinks({ target, links, proposed }: Props) {
  const t = useTranslations("ReadingLinks");
  const errors = useTranslations("Errors");
  const locale = useLocale();
  const router = useRouter();
  const most = useRef<HTMLInputElement>(null);
  const days = useRef<HTMLInputElement>(null);
  const [made, setMade] = useState<string>();
  const [copied, setCopied] = useState(false);
  const date = new Intl.DateTimeFormat(locale, { dateStyle: "long" });
  const path = { kind: target.kind, target_id: target.id };

  const { onSubmit, refusal } = useSend(async () => {
    const typed = most.current?.value.trim() ?? "";
    const { data, refusal } = await attempt(
      browserApi.POST("/api/accesses/{kind}/{target_id}/links", {
        params: { path },
        body: {
          max_uses: typed === "" ? null : Number(typed),
          days: Number(days.current?.value ?? proposed.days),
        },
      }),
    );
    if (refusal) {
      (refusal.code === "reading_link_days" ? days : most).current?.focus();
      return refusal;
    }
    setCopied(false);
    setMade(`${window.location.origin}/r/${data.token}`);
    router.refresh();
  });

  async function copy() {
    if (!made) return;
    await navigator.clipboard.writeText(made);
    setCopied(true);
  }

  return (
    <section className="flex flex-col gap-3">
      <h2 className="text-xl">{t("title")}</h2>
      <p>{t("about")}</p>
      <form onSubmit={onSubmit} noValidate className="flex flex-col items-start gap-3">
        <TextField
          ref={most}
          label={t("maxUses")}
          hint={t("maxUsesHint")}
          type="number"
          inputMode="numeric"
          min={1}
          defaultValue={proposed.uses}
          error={
            refusal &&
            refusal.code !== "reading_link_days" &&
            errors(refusal.code, { limit: refusal.limit })
          }
        />
        <TextField
          ref={days}
          label={t("days")}
          type="number"
          inputMode="numeric"
          min={1}
          defaultValue={proposed.days}
          error={
            refusal?.code === "reading_link_days" &&
            errors(refusal.code, { limit: refusal.limit })
          }
        />
        <Button type="submit" variant="secondary">
          {t("create")}
        </Button>
      </form>
      {made && (
        <div className="flex flex-col items-start gap-3">
          <Message>{t("created")}</Message>
          <TextField label={t("link")} value={made} readOnly />
          <Button variant="secondary" onClick={copy}>
            {copied ? t("copied") : t("copy")}
          </Button>
        </div>
      )}
      {links.length > 0 && (
        <ul className="flex flex-col gap-3">
          {links.map((link) => (
            <li key={link.id}>
              <Card className="flex flex-wrap items-center justify-between gap-3">
                <span className="text-sm">
                  {[
                    t("expires", { date: date.format(new Date(link.expires_at)) }),
                    link.max_uses === null
                      ? t("uses", { count: link.use_count })
                      : t("usesOf", { count: link.use_count, most: link.max_uses }),
                  ].join(" · ")}
                </span>
                <ConfirmButton
                  label={t("revoke")}
                  onConfirm={async () => {
                    const refusal = await refused(
                      browserApi.DELETE("/api/reading-links/{link_id}", {
                        params: { path: { link_id: link.id } },
                      }),
                    );
                    if (!refusal) router.refresh();
                    return refusal;
                  }}
                >
                  {t("revokeWarning")}
                </ConfirmButton>
              </Card>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
