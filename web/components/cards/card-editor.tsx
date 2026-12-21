"use client";

import { useTranslations } from "next-intl";
import { useRef, useState, type ReactNode, type RefObject } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { ChoiceField, TextAreaField } from "@/components/ui/field";
import { Markdown } from "@/components/ui/markdown";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, fieldOf, type Refusal } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useAction, useSend } from "@/lib/use-send";
import { useErrorText } from "@/lib/use-error-text";

export type Kind = components["schemas"]["Kind"];
export type CardDraft = components["schemas"]["CardDraft"];
type Faces = components["schemas"]["FacesAnswer"];

const KINDS = ["one_way", "both_ways", "cloze"] as const satisfies readonly Kind[];

type Props = {
  initial?: CardDraft;
  onKind?: (kind: Kind) => void;
  /** Sous le choix du type : ce que ce choix entraîne. */
  aboutKind?: ReactNode;
  /** Les boutons d'envoi, et ce qui les précède. */
  children: ReactNode;
  /** `action` : la valeur du bouton utilisé. `"next"` vide le formulaire pour une autre carte. */
  onSave: (draft: CardDraft, action: string) => Promise<Refusal | "next" | undefined>;
};

/** Écrire ou modifier une carte : la barre d'outils, le Markdown et un aperçu (D-49). */
export function CardEditor({ initial, onKind, aboutKind, children, onSave }: Props) {
  const t = useTranslations("CardEditor");
  const errorText = useErrorText();
  const front = useRef<HTMLTextAreaElement>(null);
  const back = useRef<HTMLTextAreaElement>(null);
  const [kind, setKind] = useState<Kind>(initial?.kind ?? "one_way");
  const [faces, setFaces] = useState<Faces[]>();
  const cloze = kind === "cloze";

  const draft = (): CardDraft => ({
    kind,
    front: front.current?.value ?? "",
    back: back.current?.value ?? "",
  });
  const toRefused = (refusal: Refusal) => {
    (fieldOf(refusal, ["back"]) ? back : front).current?.focus();
    return refusal;
  };

  const { run: preview, refusal: notShown } = useAction(async () => {
    const { data, refusal } = await attempt(
      browserApi.POST("/api/cards/preview", { body: draft() }),
    );
    setFaces(data);
    return refusal && toRefused(refusal);
  });
  const { onSubmit, refusal: notSaved } = useSend(async (event) => {
    const form = event.currentTarget;
    const submitter = event.nativeEvent.submitter as HTMLButtonElement | null;
    const result = await onSave(draft(), submitter?.value ?? "");
    if (result === "next") {
      form.reset();
      setFaces(undefined);
      front.current?.focus();
      return;
    }
    return result && toRefused(result);
  });

  const refusal = notSaved ?? notShown;
  const field = fieldOf(refusal, ["front", "back"]);
  const error = refusal && errorText(refusal);

  return (
    <form onSubmit={onSubmit} noValidate className="flex flex-col gap-5">
      {error && !field && <Message kind="error">{error}</Message>}
      <ChoiceField
        label={t("kind")}
        options={KINDS.map((value) => ({ value, label: t(`kinds.${value}`) }))}
        value={kind}
        onChange={(chosen) => {
          setKind(chosen);
          onKind?.(chosen);
          setFaces(undefined);
        }}
      />
      {aboutKind}
      <div className="flex flex-col gap-2">
        <Toolbar areas={[front, back]} cloze={cloze} />
        <TextAreaField
          ref={front}
          name="front"
          label={cloze ? t("text") : t("front")}
          hint={cloze && t("howToHide")}
          error={field === "front" && error}
          defaultValue={initial?.front}
          autoFocus
        />
      </div>
      <TextAreaField
        ref={back}
        name="back"
        label={cloze ? t("extra") : t("back")}
        hint={cloze && t("aboutExtra")}
        error={field === "back" && error}
        defaultValue={initial?.back}
      />
      {faces && (
        <section aria-label={t("preview")} className="flex flex-col gap-3">
          <p>{t("toReview", { count: faces.length })}</p>
          {faces.map(({ question, answer, extra }, index) => (
            <Card key={index} className="flex flex-col gap-3">
              <div className="font-semibold">
                <Markdown>{question}</Markdown>
              </div>
              <div className="flex flex-col gap-3 border-t border-border pt-3">
                <Markdown>{answer}</Markdown>
                {extra && <Markdown>{extra}</Markdown>}
              </div>
            </Card>
          ))}
        </section>
      )}
      {children}
      <div>
        <Button variant="ghost" onClick={preview}>
          {t("preview")}
        </Button>
      </div>
    </form>
  );
}

type Area = RefObject<HTMLTextAreaElement | null>;

/** Met en forme le texte sélectionné, dans le champ utilisé en dernier. */
function Toolbar({ areas: [front, back], cloze }: { areas: [Area, Area]; cloze: boolean }) {
  const t = useTranslations("CardEditor");
  const last = useRef<HTMLTextAreaElement>(null);
  const target = () => last.current ?? front.current;

  function surround(area: HTMLTextAreaElement | null, before: string, after: string) {
    if (!area) return;
    const { selectionStart: start, selectionEnd: end, value } = area;
    area.setRangeText(before + value.slice(start, end) + after, start, end);
    area.focus();
    area.setSelectionRange(start + before.length, end + before.length);
  }

  function makeList(area: HTMLTextAreaElement | null) {
    if (!area) return;
    const start = area.value.lastIndexOf("\n", area.selectionStart - 1) + 1;
    const end = area.selectionEnd;
    const lines = area.value.slice(start, end).split("\n");
    area.setRangeText(lines.map((line) => `- ${line}`).join("\n"), start, end, "end");
    area.focus();
  }

  function hide() {
    const numbers = [...(front.current?.value ?? "").matchAll(/\{\{c(\d+)::/g)];
    const next = Math.max(0, ...numbers.map((found) => Number(found[1]))) + 1;
    surround(front.current, `{{c${next}::`, "}}");
  }

  return (
    <div
      role="group"
      aria-label={t("format")}
      className="flex flex-wrap gap-1"
      // Le champ perd le focus quand on clique : on retient lequel c'était.
      onPointerDown={() => {
        if (document.activeElement === back.current) last.current = back.current;
        if (document.activeElement === front.current) last.current = front.current;
      }}
    >
      <Button variant="ghost" onClick={() => surround(target(), "**", "**")}>
        {t("bold")}
      </Button>
      <Button variant="ghost" onClick={() => surround(target(), "*", "*")}>
        {t("italic")}
      </Button>
      <Button variant="ghost" onClick={() => makeList(target())}>
        {t("list")}
      </Button>
      {cloze && (
        <Button variant="secondary" onClick={hide}>
          {t("hide")}
        </Button>
      )}
    </div>
  );
}
