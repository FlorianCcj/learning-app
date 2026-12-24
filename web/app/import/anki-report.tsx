"use client";

import { useTranslations } from "next-intl";
import Link from "next/link";
import { useEffect, useRef } from "react";
import { Button } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import type { AnkiReport as Report } from "@/lib/imports/notes";
import { Notes } from "./notes";

/** Un deck par sous-deck, et ce qui n'a pas été repris (D-10, D-91). */
export function AnkiReport({ report, onAgain }: { report: Report; onAgain: () => void }) {
  const t = useTranslations("Import");
  const title = useRef<HTMLHeadingElement>(null);
  useEffect(() => title.current?.focus(), []);
  const total = report.decks.reduce((sum, deck) => sum + deck.created, 0);

  return (
    <>
      <h2 ref={title} tabIndex={-1} className="text-2xl">
        {t("report")}
      </h2>
      <Message>{t("ankiCreated", { count: total, decks: report.decks.length })}</Message>
      <ul className="flex flex-col gap-2">
        {report.decks.map((deck) => (
          <li key={deck.id} className="flex flex-wrap items-baseline gap-x-3 wrap-anywhere">
            <Link href={`/decks/${deck.id}`} className="font-semibold underline">
              {deck.name}
            </Link>
            <span className="text-muted">{t("ankiDeckCards", { count: deck.created })}</span>
          </li>
        ))}
      </ul>
      <Notes notes={report.notes} />
      <div>
        <Button variant="secondary" onClick={onAgain}>
          {t("ankiAgain")}
        </Button>
      </div>
    </>
  );
}
