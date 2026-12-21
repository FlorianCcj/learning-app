"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, refused } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useAction } from "@/lib/use-send";
import type { Access } from "./types";

type Left = components["schemas"]["RightLeft"];
type Props = { access: Access & { id: string }; leaveTo: string };

/** Retirer un accès, après avoir dit ce que la personne gardera par un autre chemin (D-62). */
export function RemoveAccess({ access, leaveTo }: Props) {
  const t = useTranslations("Access");
  const common = useTranslations("Confirm");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const [left, setLeft] = useState<Left>();
  const params = { path: { access_id: access.id } };
  const invitation = access.origin === "invitation";
  const name = access.group ?? access.name ?? "";
  const label = access.is_me ? t("leave") : invitation ? t("cancel") : t("remove");

  const asking = useAction(async () => {
    const { data, refusal } = await attempt(
      browserApi.GET("/api/grants/{access_id}/right-left", { params }),
    );
    setLeft(data);
    return refusal;
  });
  const removing = useAction(async () => {
    const refusal = await refused(browserApi.DELETE("/api/grants/{access_id}", { params }));
    if (refusal) return refusal;
    setLeft(undefined);
    if (access.is_me && !left?.right) router.replace(leaveTo);
    router.refresh();
  });
  const refusal = asking.refusal ?? removing.refusal;

  return (
    <>
      <Button variant="secondary" onClick={asking.run}>
        {label}
      </Button>
      {refusal && !left && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
      {left && (
        <Dialog title={label} onClose={() => setLeft(undefined)}>
          {left.right && left.origin ? (
            <p>
              {t("stillHas", {
                name,
                right: t(`rights.${left.right}`),
                origin: t(`origins.${left.origin}`, { via: left.via ?? "" }),
              })}
            </p>
          ) : (
            <p>
              {access.is_me
                ? t("leaveWarning")
                : invitation
                  ? t("cancelWarning")
                  : t("removeWarning", { name })}
            </p>
          )}
          {removing.refusal && (
            <Message kind="error">
              {errors(removing.refusal.code, { limit: removing.refusal.limit })}
            </Message>
          )}
          <div className="flex flex-wrap gap-3">
            <Button variant="danger" onClick={removing.run}>
              {label}
            </Button>
            <Button variant="ghost" onClick={() => setLeft(undefined)}>
              {common("cancel")}
            </Button>
          </div>
        </Dialog>
      )}
    </>
  );
}
