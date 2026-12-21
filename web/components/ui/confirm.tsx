"use client";

import { useTranslations } from "next-intl";
import { useState, type ReactNode } from "react";
import type { Refusal } from "@/lib/api/refusal";
import { useAction } from "@/lib/use-send";
import { Button } from "./button";
import { Dialog } from "./dialog";
import { Message } from "./message";

type Props = {
  /** Le texte du bouton, repris comme titre de la fenêtre et comme bouton de confirmation. */
  label: string;
  /** Ce qui va changer, et si cela s'annule. */
  children: ReactNode;
  onConfirm: () => Promise<Refusal | undefined>;
  variant?: "secondary" | "danger" | "ghost";
};

/** Un bouton dont l'effet se confirme. */
export function ConfirmButton({ label, children, onConfirm, variant = "danger" }: Props) {
  const t = useTranslations("Confirm");
  const errors = useTranslations("Errors");
  const [open, setOpen] = useState(false);
  const { run, refusal } = useAction(async () => {
    const refusal = await onConfirm();
    if (!refusal) setOpen(false);
    return refusal;
  });

  return (
    <>
      <Button variant={variant} onClick={() => setOpen(true)}>
        {label}
      </Button>
      {open && (
        <Dialog title={label} onClose={() => setOpen(false)}>
          <div>{children}</div>
          {refusal && (
            <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
          )}
          <div className="flex flex-wrap gap-3">
            <Button variant={variant === "danger" ? "danger" : "primary"} onClick={run}>
              {label}
            </Button>
            <Button variant="ghost" onClick={() => setOpen(false)}>
              {t("cancel")}
            </Button>
          </div>
        </Dialog>
      )}
    </>
  );
}
