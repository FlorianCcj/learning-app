import type { ReactNode } from "react";
import { Icon } from "./icon";

/** Une phrase à remarquer. `error` est annoncé tout de suite par les lecteurs d'écran ;
 * `warning` prévient avant que le problème n'arrive. */
export function Message({ kind = "note", children }: { kind?: "note" | "warning" | "error"; children: ReactNode }) {
  const error = kind === "error";
  return (
    <p
      role={error ? "alert" : undefined}
      className={`rounded-field border px-4 py-3 ${error ? "border-danger font-semibold text-danger" : kind === "warning" ? "border-border-strong bg-surface-2" : "border-border bg-surface"}`}
    >
      {kind !== "note" && <Icon name="warning" />} {children}
    </p>
  );
}
