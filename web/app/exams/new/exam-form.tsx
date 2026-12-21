"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { CheckboxField, TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, fieldOf } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useAction, useSend } from "@/lib/use-send";
import { useErrorText } from "@/lib/use-error-text";

type Named = { id: string; name: string };
type Draft = { exam_on: string; deck_ids: string[]; label_ids: string[] };

/** Un nom, une date, ce qu'il faut savoir ; la charge par jour s'affiche avant de créer. */
export function ExamForm({ decks, labels }: { decks: Named[]; labels: Named[] }) {
  const t = useTranslations("Exams");
  const errorText = useErrorText();
  const router = useRouter();
  const name = useRef<HTMLInputElement>(null);
  const [draft, setDraft] = useState<Draft>({ exam_on: "", deck_ids: [], label_ids: [] });
  const [preview, setPreview] = useState<components["schemas"]["ExamPreview"]>();
  const latest = useRef(draft);

  const ready = ({ exam_on, deck_ids, label_ids }: Draft) =>
    exam_on !== "" && deck_ids.length + label_ids.length > 0;

  const { run: announce, refusal: notAnnounced } = useAction(async () => {
    // Un autre choix a pu être fait pendant l'envoi : seul le dernier compte.
    for (let sent; sent !== latest.current;) {
      sent = latest.current;
      if (!ready(sent)) {
        setPreview(undefined);
        continue;
      }
      const { data, refusal } = await attempt(
        browserApi.POST("/api/exams/preview", { body: sent }),
      );
      if (sent !== latest.current) continue;
      setPreview(data);
      if (refusal) return refusal;
    }
  });

  function change(changed: Partial<Draft>) {
    latest.current = { ...latest.current, ...changed };
    setDraft(latest.current);
    void announce();
  }

  const { onSubmit, refusal: notCreated } = useSend(async () => {
    if (!draft.exam_on) return { code: "exam_date_missing", limit: 0 };
    const { data, refusal } = await attempt(
      browserApi.POST("/api/exams", { body: { ...draft, name: name.current?.value ?? "" } }),
    );
    if (refusal) {
      if (fieldOf(refusal, ["name"])) name.current?.focus();
      return refusal;
    }
    router.push(`/exams/${data.id}`);
    router.refresh();
  });

  const refusal = notCreated ?? notAnnounced;
  const field = fieldOf(refusal, ["name", "exam_date", "exam_too"]);
  const error = refusal && errorText(refusal);
  const choices = (title: string, key: "deck_ids" | "label_ids", found: Named[]) =>
    found.length > 0 && (
      <fieldset>
        <legend className="font-semibold">{title}</legend>
        {found.map(({ id, name }) => (
          <div key={id} className="wrap-anywhere">
            <CheckboxField
              label={name}
              checked={draft[key].includes(id)}
              onChange={({ target }) =>
                change({
                  [key]: target.checked
                    ? [...draft[key], id]
                    : draft[key].filter((other) => other !== id),
                })
              }
            />
          </div>
        ))}
      </fieldset>
    );

  return (
    <form onSubmit={onSubmit} noValidate className="flex flex-col gap-5">
      {error && !field && <Message kind="error">{error}</Message>}
      <TextField
        ref={name}
        label={t("name")}
        error={field === "name" && error}
        autoComplete="off"
        autoFocus
      />
      <TextField
        type="date"
        label={t("date")}
        value={draft.exam_on}
        onChange={({ target }) => change({ exam_on: target.value })}
        error={field && field !== "name" && error}
      />
      {choices(t("decks"), "deck_ids", decks)}
      {choices(t("labels"), "label_ids", labels)}
      <div aria-live="polite">
        {preview && (
          <Message>
            {t("load", {
              cards: preview.load.card_count,
              days: preview.days_left,
              fresh: preview.load.new_per_day,
              known: preview.load.known_per_day,
            })}
          </Message>
        )}
      </div>
      <div>
        <Button type="submit">{t("create")}</Button>
      </div>
    </form>
  );
}
