import { useTranslations } from "next-intl";
import { useEffect, useRef } from "react";
import type { components } from "@/lib/api/schema";

type Props = {
  /** 0 : il n'y avait rien à réviser. */
  reviewed: number;
  nextReturn: components["schemas"]["ReviewAnswer"]["next_return"];
};

export function Ended({ reviewed, nextReturn }: Props) {
  const t = useTranslations("Review");
  const title = useRef<HTMLHeadingElement>(null);
  // La dernière carte vient de disparaître : le focus, et donc l'annonce, passe au bilan.
  useEffect(() => title.current?.focus(), []);

  return (
    <div className="flex flex-col gap-2">
      <h2 ref={title} tabIndex={-1} className="text-2xl">
        {reviewed > 0 ? t("ended") : t("nothing")}
      </h2>
      {reviewed > 0 && <p>{t("reviewed", { count: reviewed })}</p>}
      {nextReturn && (
        <p>{t(nextReturn.days === 1 ? "nextTomorrow" : "nextInDays", nextReturn)}</p>
      )}
    </div>
  );
}
