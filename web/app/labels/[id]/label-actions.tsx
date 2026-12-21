"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useRef } from "react";
import { Button } from "@/components/ui/button";
import { ConfirmButton } from "@/components/ui/confirm";
import { TextField } from "@/components/ui/field";
import { Menu } from "@/components/ui/menu";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import { useSend } from "@/lib/use-send";
import { useErrorText } from "@/lib/use-error-text";

type Props = {
  labelId: string;
  name: string;
  /** Un dossier : les autres sont concernés. */
  shared: boolean;
  persons: number;
  canRename: boolean;
  isCreator: boolean;
};

export function LabelActions({ labelId, name, shared, persons, canRename, isCreator }: Props) {
  const t = useTranslations("Labels");
  const folders = useTranslations("Folders");
  const errorText = useErrorText();
  const router = useRouter();
  const newName = useRef<HTMLInputElement>(null);
  const params = { path: { label_id: labelId } };
  const { onSubmit, refusal } = useSend(async () => {
    const body = { name: newName.current?.value ?? "" };
    const refusal = await refused(browserApi.PUT("/api/labels/{label_id}", { params, body }));
    if (!refusal) router.refresh();
    return refusal;
  });
  if (!canRename && !isCreator) return null;

  return (
    <Menu title={shared ? folders("manage") : t("manage")}>
      {canRename && (
        <form onSubmit={onSubmit} noValidate className="flex flex-col items-start gap-3">
          <TextField
            ref={newName}
            label={t("name")}
            defaultValue={name}
            error={refusal && errorText(refusal)}
            autoComplete="off"
          />
          <Button type="submit" variant="secondary">
            {t("rename")}
          </Button>
        </form>
      )}
      {isCreator && shared && (
        <ConfirmButton
          label={folders("stop")}
          onConfirm={async () => {
            const refusal = await refused(
              browserApi.DELETE("/api/labels/{label_id}/sharing", { params }),
            );
            if (!refusal) router.refresh();
            return refusal;
          }}
        >
          {folders("stopWarning", { count: persons })}
        </ConfirmButton>
      )}
      {isCreator && (
        <ConfirmButton
          label={shared ? folders("delete") : t("delete")}
          onConfirm={async () => {
            const refusal = await refused(
              browserApi.DELETE("/api/labels/{label_id}", { params }),
            );
            if (refusal) return refusal;
            router.replace("/decks");
            router.refresh();
          }}
        >
          {shared ? folders("deleteWarning") : t("deleteWarning")}
        </ConfirmButton>
      )}
    </Menu>
  );
}
