"use client";

import { useTranslations } from "next-intl";
import { useEffect, useRef } from "react";
import { Button, ButtonLink } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import type { Report } from "@/lib/imports/notes";
import { saveFile } from "@/lib/save-file";
import { Notes } from "./notes";

export function ImportReport({ report, onAgain }: { report: Report; onAgain: () => void }) {
  const t = useTranslations("Import");
  const title = useRef<HTMLHeadingElement>(null);
  useEffect(() => title.current?.focus(), []);

  const download = () =>
    saveFile(
      t("reportFile"),
      report.notes
        .map(({ reason, line, text }) =>
          [t("line", { line }), t(`reasons.${reason}`, { count: 1 }), text]
            .filter(Boolean)
            .join(" · "),
        )
        .join("\n"),
    );

  return (
    <>
      <h2 ref={title} tabIndex={-1} className="text-2xl">
        {t("report")}
      </h2>
      <Message>
        {t("created", { count: report.created, deck: report.deck_name })}{" "}
        {t("total", { count: report.card_count })}
      </Message>
      <Notes notes={report.notes} />
      <div className="flex flex-wrap gap-3">
        <ButtonLink href={`/decks/${report.deck_id}`}>{t("openDeck")}</ButtonLink>
        <Button variant="secondary" onClick={onAgain}>
          {t("again")}
        </Button>
        {report.notes.length > 0 && (
          <Button variant="ghost" onClick={download}>
            {t("download")}
          </Button>
        )}
      </div>
    </>
  );
}
