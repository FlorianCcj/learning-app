"use client";

import { useTranslations } from "next-intl";
import { useId, useState } from "react";
import { TextField } from "@/components/ui/field";
import { browserApi } from "@/lib/api/browser";
import type { components } from "@/lib/api/schema";

type Suggestion = components["schemas"]["TagSuggestionAnswer"];

type Props = {
  name: string;
  label: string;
  hint?: string;
  defaultValue: string;
  error?: string | false;
};

/** Saisie libre ; pendant la frappe, l'app propose celles qui existent, avec leur nombre de
 * decks (D-111). Plusieurs étiquettes publiques se séparent par des virgules. */
export function PublicTagsField({ name, label, hint, defaultValue, error }: Props) {
  const t = useTranslations("Catalog");
  const list = useId();
  const [suggestions, setSuggestions] = useState<Suggestion[]>([]);
  const [typed, setTyped] = useState(defaultValue);
  const done = typed
    .split(",")
    .slice(0, -1)
    .map((tag) => tag.trim())
    .filter(Boolean);
  const last = typed.split(",").at(-1)?.trim() ?? "";

  async function suggest(value: string) {
    setTyped(value);
    const current = value.split(",").at(-1)?.trim() ?? "";
    const { data } = await browserApi.GET("/api/catalog/tags", {
      params: { query: { text: current } },
    });
    setSuggestions(data ?? []);
  }

  return (
    <>
      <TextField
        name={name}
        label={label}
        hint={hint}
        list={list}
        defaultValue={defaultValue}
        autoComplete="off"
        error={error}
        onChange={({ target }) => suggest(target.value)}
      />
      <datalist id={list}>
        {suggestions
          .filter((tag) => tag.name !== last)
          .map((tag) => (
            <option
              key={tag.name}
              value={[...done, tag.name].join(", ")}
              label={t("suggestion", { name: tag.name, count: tag.deck_count })}
            />
          ))}
      </datalist>
    </>
  );
}
