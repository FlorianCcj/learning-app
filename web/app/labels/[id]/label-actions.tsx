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

export function LabelActions({ labelId, name }: { labelId: string; name: string }) {
  const t = useTranslations("Labels");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const newName = useRef<HTMLInputElement>(null);
  const params = { path: { label_id: labelId } };
  const { onSubmit, refusal } = useSend(async () => {
    const body = { name: newName.current?.value ?? "" };
    const refusal = await refused(browserApi.PUT("/api/labels/{label_id}", { params, body }));
    if (!refusal) router.refresh();
    return refusal;
  });

  return (
    <Menu title={t("manage")}>
      <form onSubmit={onSubmit} noValidate className="flex flex-col items-start gap-3">
        <TextField
          ref={newName}
          label={t("name")}
          defaultValue={name}
          error={refusal && errors(refusal.code, { limit: refusal.limit })}
          autoComplete="off"
        />
        <Button type="submit" variant="secondary">
          {t("rename")}
        </Button>
      </form>
      <ConfirmButton
        label={t("delete")}
        onConfirm={async () => {
          const refusal = await refused(browserApi.DELETE("/api/labels/{label_id}", { params }));
          if (refusal) return refusal;
          router.replace("/decks");
          router.refresh();
        }}
      >
        {t("deleteWarning")}
      </ConfirmButton>
    </Menu>
  );
}
