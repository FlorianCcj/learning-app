"use client";

import { useEffect, useId, useRef, type ReactNode } from "react";

type Props = { title: ReactNode; onClose: () => void; children: ReactNode };

/** Fenêtre par-dessus la page. Le navigateur y garde le focus, le rend à la fermeture, et la
 * ferme avec Échap. */
export function Dialog({ title, onClose, children }: Props) {
  const dialog = useRef<HTMLDialogElement>(null);
  const id = useId();
  useEffect(() => {
    const shown = dialog.current;
    shown?.showModal();
    return () => shown?.close();
  }, []);

  return (
    <dialog ref={dialog} aria-labelledby={id} onClose={onClose} className="dialog">
      <div className="flex flex-col gap-5">
        <h2 id={id} className="text-2xl wrap-anywhere">
          {title}
        </h2>
        {children}
      </div>
    </dialog>
  );
}
