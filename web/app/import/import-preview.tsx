"use client";

import { useTranslations } from "next-intl";
import { useEffect, useRef, useState, type RefObject } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { CheckboxField, SelectField, TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, fieldOf } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import type { Preview, Report } from "@/lib/imports/notes";
import { splitNames } from "@/lib/names";
import { useSend } from "@/lib/use-send";
import { Notes } from "./notes";
import { useErrorText } from "@/lib/use-error-text";

type Props = {
  preview: Preview;
  fileName: string;
  decks: components["schemas"]["DeckAnswer"][];
  destination: string | null;
  onSeparator: (separator: string) => void;
  onDestination: (deckId: string | null) => void;
  onCancel: () => void;
  onReport: (report: Report) => void;
};

const firstNames = (names: string[], most = 10) =>
  names.slice(0, most).join(", ") + (names.length > most ? "…" : "");

const SEPARATORS = { ";": "semicolon", ",": "comma", "\t": "tab" } as const;

export function ImportPreview({
  preview,
  fileName,
  decks,
  destination,
  onSeparator,
  onDestination,
  onCancel,
  onReport,
}: Props) {
  const t = useTranslations("Import");
  const errorText = useErrorText();
  const title = useRef<HTMLHeadingElement>(null);
  const name = useRef<HTMLInputElement>(null);
  const [duplicates, setDuplicates] = useState(false);
  const [eachCard, setEachCard] = useState(true);
  const allCards = useRef<HTMLInputElement>(null);
  const deckLabels = useRef<HTMLInputElement>(null);
  const publicTags = useRef<HTMLInputElement>(null);
  const names = (input: RefObject<HTMLInputElement | null>) =>
    splitNames(input.current?.value ?? "");
  useEffect(() => title.current?.focus(), []);

  const { onSubmit, refusal } = useSend(async () => {
    const { data, refusal } = await attempt(
      browserApi.POST("/api/imports/{import_id}/confirmation", {
        params: { path: { import_id: preview.id } },
        body: {
          deck_id: destination,
          deck_name: name.current?.value,
          keep_duplicates: duplicates,
          labels: {
            all_cards: names(allCards),
            each_card: eachCard,
            deck: names(deckLabels),
            public_tags: names(publicTags),
          },
        },
      }),
    );
    if (refusal) return refusal;
    onReport(data);
  });
  const field = fieldOf(refusal, ["name"]);
  const error = refusal && errorText(refusal);
  const count = preview.to_create + (duplicates ? preview.duplicates : 0);
  const { separator } = preview;

  return (
    <form onSubmit={onSubmit} noValidate className="flex flex-col gap-5">
      <div className="flex flex-col gap-1">
        <h2 ref={title} tabIndex={-1} className="text-2xl">
          {t("before")}
        </h2>
        <p className="text-muted wrap-anywhere">{fileName}</p>
      </div>
      {error && !field && <Message kind="error">{error}</Message>}
      {preview.converted && <Message>{t("converted")}</Message>}
      {separator && (
        <SelectField
          label={t("separator")}
          defaultValue={separator}
          onChange={({ target }) => onSeparator(target.value)}
        >
          {Object.entries(SEPARATORS).map(([value, text]) => (
            <option key={value} value={value}>
              {t(`separators.${text}`)}
            </option>
          ))}
          {!(separator in SEPARATORS) && <option value={separator}>{separator}</option>}
        </SelectField>
      )}
      <section className="flex flex-col gap-3">
        <h3 className="text-xl">{t("toCreate", { count })}</h3>
        <ul className="flex flex-col gap-3 whitespace-pre-wrap wrap-anywhere">
          {preview.first_cards.map((card) => (
            <li key={card.line}>
              <Card className="flex flex-col gap-1">
                <span className="font-semibold">{card.front}</span>
                <span>{card.back}</span>
              </Card>
            </li>
          ))}
        </ul>
        {count > preview.first_cards.length && preview.first_cards.length > 0 && (
          <p className="text-muted">
            {t("others", { count: count - preview.first_cards.length })}
          </p>
        )}
      </section>
      <Notes notes={preview.notes} />
      {preview.duplicates > 0 && (
        <CheckboxField
          label={t("keepDuplicates", { count: preview.duplicates })}
          checked={duplicates}
          onChange={({ target }) => setDuplicates(target.checked)}
        />
      )}
      <SelectField
        label={t("where")}
        defaultValue={destination ?? ""}
        hint={destination && t("onlyAdds")}
        onChange={({ target }) => onDestination(target.value || null)}
      >
        <option value="">{t("newDeck")}</option>
        {decks.map((deck) => (
          <option key={deck.id} value={deck.id}>
            {deck.name}
          </option>
        ))}
      </SelectField>
      {!destination && (
        <>
          <TextField
            ref={name}
            label={t("name")}
            defaultValue={preview.deck_name}
            error={field && error}
            autoComplete="off"
          />
          <TextField
            ref={deckLabels}
            label={t("deckLabels")}
            hint={t("commas")}
            defaultValue={preview.labels.deck.join(", ")}
            autoComplete="off"
          />
          {preview.labels.public_tags.length > 0 && (
            <TextField
              ref={publicTags}
              label={t("publicTags")}
              hint={t("aboutPublicTags")}
              defaultValue={preview.labels.public_tags.join(", ")}
              autoComplete="off"
            />
          )}
        </>
      )}
      <TextField
        ref={allCards}
        label={t("cardLabels")}
        hint={t("commas")}
        defaultValue={preview.labels.all_cards.join(", ")}
        autoComplete="off"
      />
      {preview.card_labels.length > 0 && (
        <CheckboxField
          label={t("eachCard", { names: firstNames(preview.card_labels) })}
          checked={eachCard}
          onChange={({ target }) => setEachCard(target.checked)}
        />
      )}
      <div className="flex flex-wrap gap-3">
        {count > 0 && <Button type="submit">{destination ? t("add") : t("import")}</Button>}
        <Button variant="ghost" onClick={onCancel}>
          {t("otherFile")}
        </Button>
      </div>
    </form>
  );
}
