"use client";

import { useTranslations } from "next-intl";
import { useState } from "react";
import { FileField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import type { AnkiReport as AnkiReportData, Preview, Report } from "@/lib/imports/notes";
import { useAction } from "@/lib/use-send";
import { AnkiReport } from "./anki-report";
import { ImportPreview } from "./import-preview";
import { ImportReport } from "./import-report";
import { useErrorText } from "@/lib/use-error-text";

type Props = {
  decks: components["schemas"]["DeckAnswer"][];
  /** Le deck à compléter, ou aucun : un nouveau deck est proposé. */
  deckId: string | null;
  maxMb: number;
};

const ACCEPTED = ".csv,.tsv,.txt,.md,.markdown,.apkg,.colpkg";
const ANKI = /\.(apkg|colpkg)$/i;
const BYTES_PER_MB = 1_000_000;

/** Choisir un fichier, vérifier l'aperçu, lire le rapport (D-74). */
export function ImportFlow({ decks, deckId, maxMb }: Props) {
  const t = useTranslations("Import");
  const errorText = useErrorText();
  const [destination, setDestination] = useState(deckId);
  const [file, setFile] = useState<File>();
  const [preview, setPreview] = useState<Preview>();
  const [report, setReport] = useState<Report>();
  const [ankiReport, setAnkiReport] = useState<AnkiReportData>();

  /** Un deck Anki est importé tout de suite : un deck par sous-deck, sans destination. */
  const { run: readAnki, refusal: ankiRefusal } = useAction(async (file: File) => {
    if (file.size > maxMb * BYTES_PER_MB) return { code: "anki_file_too_big", limit: maxMb };
    const { data, refusal } = await attempt(
      browserApi.POST("/api/imports/anki", {
        params: { header: { "x-file-name": encodeURIComponent(file.name) } },
        headers: { "Content-Type": "application/octet-stream" },
        body: file as unknown as string,
        bodySerializer: (body) => body as unknown as File,
      }),
    );
    if (refusal) return refusal;
    setAnkiReport(data);
  });

  /** Le fichier n'est gardé que par cette page : changer de séparateur le relit (D-125). */
  const { run: read, refusal } = useAction(
    async (file: File, destination: string | null, separator?: string) => {
      if (file.size > maxMb * BYTES_PER_MB) return { code: "file_too_big", limit: maxMb };
      const { data, refusal } = await attempt(
        browserApi.POST("/api/imports", {
          params: {
            query: { separator, deck_id: destination ?? undefined },
            header: { "x-file-name": encodeURIComponent(file.name) },
          },
          headers: { "Content-Type": "application/octet-stream" },
          body: file as unknown as string,
          bodySerializer: (body) => body as unknown as File,
        }),
      );
      if (refusal) return refusal;
      setFile(file);
      setDestination(destination);
      setPreview(data);
    },
  );

  const shown = refusal ?? ankiRefusal;

  if (ankiReport) {
    return <AnkiReport report={ankiReport} onAgain={() => setAnkiReport(undefined)} />;
  }

  if (report) {
    return (
      <ImportReport
        report={report}
        onAgain={() => {
          setDestination(report.deck_id);
          setPreview(undefined);
          setReport(undefined);
        }}
      />
    );
  }

  return (
    <>
      {shown && <Message kind="error">{errorText(shown)}</Message>}
      {preview && file ? (
        <ImportPreview
          key={preview.id}
          preview={preview}
          fileName={file.name}
          decks={decks}
          destination={destination}
          onSeparator={(separator) => read(file, destination, separator)}
          onDestination={(id) => read(file, id, preview.separator ?? undefined)}
          onCancel={() => setPreview(undefined)}
          onReport={setReport}
        />
      ) : (
        <>
          <FileField
            label={t("file")}
            hint={t("formats", { limit: maxMb })}
            accept={ACCEPTED}
            onChange={({ target }) => {
              const [chosen] = target.files ?? [];
              target.value = ""; // choisir deux fois le même fichier doit marcher
              if (chosen)
                return ANKI.test(chosen.name) ? readAnki(chosen) : read(chosen, destination);
            }}
          />
          <div className="flex flex-col gap-2">
            <p>{t("howTable")}</p>
            <p>{t("howMarkdown")}</p>
            <p>{t("howAnki")}</p>
            <p className="flex flex-wrap gap-x-6">
              {["exemple.csv", "exemple.md"].map((name) => (
                <a
                  key={name}
                  href={`/${name}`}
                  download
                  className="inline-flex min-h-11 items-center underline"
                >
                  {t("example", { name })}
                </a>
              ))}
            </p>
          </div>
        </>
      )}
    </>
  );
}
