import type { ComponentProps } from "react";

type CardProps = ComponentProps<"div"> & {
  /** Fond de papier du style choisi : réservé aux cartes à réviser et à leur aperçu. */
  paper?: boolean;
};

export function Card({ paper, className = "", ...div }: CardProps) {
  return <div {...div} className={`card p-5 ${paper ? "paper pl-(--ui-paper-inset)" : ""} ${className}`.trim()} />;
}
