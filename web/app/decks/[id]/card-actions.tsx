"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { LabelEditor } from "@/components/labels/label-editor";
import { Button } from "@/components/ui/button";
import { ConfirmButton } from "@/components/ui/confirm";
import { Menu } from "@/components/ui/menu";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import { useAction } from "@/lib/use-send";
import { EditCard } from "./edit-card";

type Props = {
  cardId: string;
  suspended: boolean;
  started: boolean;
  /** Mes étiquettes sur cette carte, puis toutes les miennes. */
  labels: string[];
  mine: string[];
  /** Un confort : le refus vient de l'API. */
  canEdit: boolean;
  canDelete: boolean;
  /** Absent sans le droit de gestion, ou si personne d'autre n'a accès au deck (D-59). */
  forAll?: { suspended: boolean };
};

export function CardActions({
  cardId,
  suspended,
  started,
  labels,
  mine,
  canEdit,
  canDelete,
  forAll,
}: Props) {
  const t = useTranslations("CardActions");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const params = { path: { card_id: cardId } };
  const ACTIONS = {
    suspend: () => browserApi.PUT("/api/cards/{card_id}/suspension", { params }),
    resume: () => browserApi.DELETE("/api/cards/{card_id}/suspension", { params }),
    suspendForAll: () => browserApi.PUT("/api/cards/{card_id}/suspension-for-all", { params }),
    resumeForAll: () => browserApi.DELETE("/api/cards/{card_id}/suspension-for-all", { params }),
    reset: () => browserApi.DELETE("/api/cards/{card_id}/progress", { params }),
    delete: () => browserApi.DELETE("/api/cards/{card_id}", { params }),
  };

  async function change(action: keyof typeof ACTIONS) {
    const refusal = await refused(ACTIONS[action]());
    if (!refusal) router.refresh();
    return refusal;
  }
  const { run, refusal } = useAction(change);

  return (
    // Un changement d'état referme le menu.
    <Menu key={`${suspended}-${started}-${forAll?.suspended}`} title={t("title")}>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
      {canEdit && <EditCard cardId={cardId} />}
      <LabelEditor target={{ cardId }} current={labels} mine={mine} />
      {/* Suspendre et remettre à zéro ne valent que pour soi (D-50). */}
      <Button variant="secondary" onClick={() => run(suspended ? "resume" : "suspend")}>
        {suspended ? t("resume") : t("suspend")}
      </Button>
      {forAll?.suspended && (
        <Button variant="secondary" onClick={() => run("resumeForAll")}>
          {t("resumeForAll")}
        </Button>
      )}
      {forAll && !forAll.suspended && (
        <ConfirmButton
          variant="secondary"
          label={t("suspendForAll")}
          onConfirm={() => change("suspendForAll")}
        >
          {t("suspendForAllWarning")}
        </ConfirmButton>
      )}
      {started && (
        <ConfirmButton variant="secondary" label={t("reset")} onConfirm={() => change("reset")}>
          {t("resetWarning")}
        </ConfirmButton>
      )}
      {canDelete && (
        <ConfirmButton label={t("delete")} onConfirm={() => change("delete")}>
          {t("deleteWarning")}
        </ConfirmButton>
      )}
    </Menu>
  );
}
