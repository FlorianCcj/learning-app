"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { PutInFolder } from "@/components/labels/put-in-folder";
import { LabelEditor } from "@/components/labels/label-editor";
import { CopyCard } from "@/components/cards/copy-card";
import { ReportError } from "@/components/cards/report-error";
import { Button, ButtonLink } from "@/components/ui/button";
import { ConfirmButton } from "@/components/ui/confirm";
import { Menu } from "@/components/ui/menu";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused, type Refusal } from "@/lib/api/refusal";
import { useAction } from "@/lib/use-send";
import { EditCard } from "./edit-card";
import { useErrorText } from "@/lib/use-error-text";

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
  canShare: boolean;
  /** Copier et signaler une erreur demandent un compte. */
  canCopy: boolean;
  canReport: boolean;
  /** Absent sans le droit de gestion, ou si personne d'autre n'a accès au deck (D-59). */
  forAll?: { suspended: boolean };
  onDelete: () => Promise<Refusal | undefined>;
  /** Une action du menu est faite, sauf supprimer. */
  onDone: () => void;
};

export function CardActions({
  cardId,
  suspended,
  started,
  labels,
  mine,
  canEdit,
  canDelete,
  canShare,
  canCopy,
  canReport,
  forAll,
  onDelete,
  onDone,
}: Props) {
  const t = useTranslations("CardActions");
  const errorText = useErrorText();
  const router = useRouter();
  const params = { path: { card_id: cardId } };
  const ACTIONS = {
    suspend: () => browserApi.PUT("/api/cards/{card_id}/suspension", { params }),
    resume: () => browserApi.DELETE("/api/cards/{card_id}/suspension", { params }),
    suspendForAll: () => browserApi.PUT("/api/cards/{card_id}/suspension-for-all", { params }),
    resumeForAll: () =>
      browserApi.DELETE("/api/cards/{card_id}/suspension-for-all", { params }),
    reset: () => browserApi.DELETE("/api/cards/{card_id}/progress", { params }),
  };

  async function change(action: keyof typeof ACTIONS) {
    const refusal = await refused(ACTIONS[action]());
    if (refusal) return refusal;
    onDone();
    router.refresh();
  }
  const { run, refusal } = useAction(change);

  return (
    // Un changement d'état referme le menu.
    <Menu key={`${suspended}-${started}-${forAll?.suspended}`} title={t("title")}>
      {refusal && <Message kind="error">{errorText(refusal)}</Message>}
      {canEdit && <EditCard cardId={cardId} onSaved={onDone} />}
      <LabelEditor target={{ cardId }} current={labels} mine={mine} onSaved={onDone} />
      {canShare && (
        <ButtonLink href={`/cards/${cardId}/access`} variant="secondary">
          {t("share")}
        </ButtonLink>
      )}
      {canShare && canCopy && <PutInFolder target={{ cardId }} already={[]} onSaved={onDone} />}
      {canCopy && <CopyCard cardId={cardId} started={started} onSaved={onDone} />}
      {/* Qui peut modifier la carte la corrige. */}
      {canReport && !canEdit && <ReportError cardId={cardId} onSaved={onDone} />}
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
        <ConfirmButton label={t("delete")} onConfirm={onDelete}>
          {t("deleteWarning")}
        </ConfirmButton>
      )}
    </Menu>
  );
}
