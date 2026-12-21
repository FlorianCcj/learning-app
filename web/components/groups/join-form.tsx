"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { ChoiceField, TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useAction, useSend } from "@/lib/use-send";
import { TrackingNotice } from "./tracking-notice";

type Preview = components["schemas"]["CodePreviewAnswer"];

/** Sur une seule page : le code, puis le nom du groupe et le choix de montrer son nom, sans
 * réponse cochée d'avance (CA-67, CA-81). */
export function JoinForm({ initial }: { initial?: string }) {
  const t = useTranslations("Join");
  const g = useTranslations("Groups");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const code = useRef<HTMLInputElement>(null);
  const [preview, setPreview] = useState<Preview>();
  const [show, setShow] = useState<"" | "yes" | "no">("");
  const [waiting, setWaiting] = useState(false);
  const [share, setShare] = useState(true);

  const { onSubmit, refusal } = useSend(async () => {
    setPreview(undefined);
    setWaiting(false);
    const { data, refusal } = await attempt(
      browserApi.POST("/api/group-links/look-up", {
        body: { code: code.current?.value ?? "" },
      }),
    );
    if (refusal) {
      code.current?.focus();
      return refusal;
    }
    setPreview(data);
  });

  const joining = useAction(async () => {
    const { data, refusal } = await attempt(
      browserApi.POST("/api/group-links/join", {
        body: {
          code: code.current?.value ?? "",
          show_name: show === "" ? null : show === "yes",
          share_progress: share,
        },
      }),
    );
    if (refusal) return refusal;
    if (data.entry === "member") {
      router.push(`/groups/${data.group_id}`);
      return;
    }
    setWaiting(true);
  });

  const lookedUp = useRef(false);
  useEffect(() => {
    if (initial && !lookedUp.current) {
      lookedUp.current = true;
      code.current?.form?.requestSubmit();
    }
  }, [initial]);

  return (
    <div className="flex flex-col gap-4">
      <form onSubmit={onSubmit} noValidate className="flex flex-col items-start gap-3">
        <TextField
          ref={code}
          label={t("code")}
          hint={t("codeHint")}
          defaultValue={initial}
          autoComplete="off"
          autoCapitalize="characters"
          spellCheck={false}
          error={refusal && errors(refusal.code, { limit: refusal.limit })}
        />
        <Button type="submit" variant="secondary">
          {t("lookUp")}
        </Button>
      </form>
      {preview && (
        <Card className="flex flex-col items-start gap-3" aria-live="polite">
          <h2 className="text-xl wrap-anywhere">{preview.group_name}</h2>
          {preview.entry === "member" ? (
            <p>{t("alreadyIn")}</p>
          ) : preview.entry === "waiting" || waiting ? (
            <Message>{t("waiting")}</Message>
          ) : (
            <>
              {preview.needs_approval && <p>{t("needsApproval")}</p>}
              <ChoiceField
                label={g("showName")}
                options={[
                  { value: "yes", label: g("yes") },
                  { value: "no", label: g("no") },
                ]}
                value={show}
                onChange={setShow}
              />
              <p className="text-sm text-muted">{g("showNameHint")}</p>
              <TrackingNotice trackedBy={preview.tracked_by} share={share} onShare={setShare} />
              {joining.refusal && (
                <Message kind="error">
                  {errors(joining.refusal.code, { limit: joining.refusal.limit })}
                </Message>
              )}
              <Button onClick={joining.run}>
                {preview.needs_approval ? t("ask") : t("enter")}
              </Button>
            </>
          )}
        </Card>
      )}
    </div>
  );
}
