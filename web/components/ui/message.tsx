import type { ReactNode } from "react";
import { Icon } from "./icon";

/** Une phrase à remarquer. `error` est annoncé tout de suite par les lecteurs d'écran. */
export function Message({ kind = "note", children }: { kind?: "note" | "error"; children: ReactNode }) {
  const error = kind === "error";
  return (
    <p
      role={error ? "alert" : undefined}
      className={`rounded-field border px-4 py-3 ${error ? "border-danger font-semibold text-danger" : "border-border bg-surface"}`}
    >
      {error && <Icon name="warning" />} {children}
    </p>
  );
}
