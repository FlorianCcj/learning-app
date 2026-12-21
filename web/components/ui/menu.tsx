import type { ReactNode } from "react";

/** Actions moins courantes, derrière un bouton. S'ouvre au clavier comme au toucher. */
export function Menu({ title, children }: { title: ReactNode; children: ReactNode }) {
  return (
    <details>
      <summary className="btn btn-ghost w-fit">{title}</summary>
      <div className="flex flex-wrap gap-3 pt-2">{children}</div>
    </details>
  );
}
