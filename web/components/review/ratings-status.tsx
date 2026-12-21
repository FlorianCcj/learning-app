"use client";

import { useTranslations } from "next-intl";
import { useEffect, useSyncExternalStore } from "react";
import { Button } from "@/components/ui/button";
import { NOTHING } from "@/lib/review/outbox";
import { ratings } from "@/lib/review/ratings";

const RETRY_MS = 15_000;

/** Sur tous les écrans : combien de notes attendent le réseau, puis qu'elles sont parties. */
export function RatingsStatus() {
  const t = useTranslations("Ratings");
  const { waiting, leftOut, recovered } = useSyncExternalStore(
    ratings.subscribe,
    ratings.state,
    () => NOTHING,
  );

  useEffect(() => {
    const retry = () => void ratings.retry();
    retry();
    const timer = setInterval(retry, RETRY_MS);
    window.addEventListener("online", retry);
    return () => {
      clearInterval(timer);
      window.removeEventListener("online", retry);
    };
  }, []);

  const done = waiting === 0 && (recovered || leftOut > 0);
  return (
    <div role="status">
      {(waiting > 0 || done) && (
        <p className="flex flex-wrap items-center gap-x-4 border-b border-border bg-surface-2 px-6 py-2">
          <span>
            {waiting > 0 && t("waiting", { count: waiting })}
            {done && recovered && t("saved")}
            {leftOut > 0 && <> {t("leftOut", { count: leftOut })}</>}
          </span>
          {done && (
            <Button variant="ghost" onClick={ratings.dismiss}>
              {t("close")}
            </Button>
          )}
        </p>
      )}
    </div>
  );
}
