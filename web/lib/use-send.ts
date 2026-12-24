"use client";

import { useRef, useState, type SubmitEvent } from "react";
import type { Refusal } from "./api/refusal";

/**
 * Une action envoyée à l'API : une seule à la fois, et son refus s'il y en a un.
 * Le bouton n'est pas désactivé pendant l'envoi : il perdrait le focus du clavier.
 */
export function useAction<Args extends unknown[]>(
  action: (...args: Args) => Promise<Refusal | undefined>,
) {
  const running = useRef(false);
  const [refusal, setRefusal] = useState<Refusal>();

  async function run(...args: Args) {
    if (running.current) return;
    running.current = true;
    try {
      setRefusal(await action(...args));
    } finally {
      running.current = false;
    }
  }

  return { run, refusal };
}

/** Envoi d'un formulaire. Le texte reste en place s'il est refusé. */
export function useSend(send: (event: SubmitEvent<HTMLFormElement>) => Promise<Refusal | undefined>) {
  const { run, refusal } = useAction(send);

  function onSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    return run(event);
  }

  return { onSubmit, refusal };
}
