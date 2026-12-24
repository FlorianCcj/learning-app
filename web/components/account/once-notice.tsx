"use client";

import { useTranslations } from "next-intl";
import { useSyncExternalStore } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { SignInLink } from "./sign-in-link";

const KEY = "told-about-browser-data";
const listeners = new Set<() => void>();

function wasTold() {
  try {
    return localStorage.getItem(KEY) !== null;
  } catch {
    return false;
  }
}

function remember() {
  try {
    localStorage.setItem(KEY, "1");
  } catch {
    // Stockage indisponible : le message reviendra.
  }
  for (const listener of listeners) listener();
}

/** Dit une seule fois que vider le navigateur fait perdre les decks (D-77). */
export function OnceNotice() {
  const t = useTranslations("Account");
  const told = useSyncExternalStore(
    (listener) => {
      listeners.add(listener);
      return () => void listeners.delete(listener);
    },
    wasTold,
    () => true,
  );
  if (told) return null;

  return (
    <Card className="flex flex-col items-start gap-3">
      <p>{t("browserData")}</p>
      <div className="flex flex-wrap gap-3">
        <Button onClick={remember}>{t("understood")}</Button>
        <SignInLink variant="ghost" />
      </div>
    </Card>
  );
}
