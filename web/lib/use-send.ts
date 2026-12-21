"use client";

import { useRef, useState, type SubmitEvent } from "react";
import type { Refusal } from "./api/refusal";

/**
 * Envoi d'un formulaire : un seul à la fois, et le texte reste en place s'il est refusé.
 * Le bouton n'est pas désactivé pendant l'envoi : il perdrait le focus du clavier.
 */
export function useSend(send: (event: SubmitEvent<HTMLFormElement>) => Promise<Refusal | undefined>) {
  const sending = useRef(false);
  const [refusal, setRefusal] = useState<Refusal>();

  async function onSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    if (sending.current) return;
    sending.current = true;
    try {
      setRefusal(await send(event));
    } finally {
      sending.current = false;
    }
  }

  return { onSubmit, refusal };
}
