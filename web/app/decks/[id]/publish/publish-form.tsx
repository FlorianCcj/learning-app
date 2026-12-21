"use client";

import { useLocale, useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { LANGUAGES } from "@/components/catalog/languages";
import { PublicTagsField } from "@/components/catalog/public-tags-field";
import { Button } from "@/components/ui/button";
import { ConfirmButton } from "@/components/ui/confirm";
import { SelectField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useSend } from "@/lib/use-send";
import { useErrorText } from "@/lib/use-error-text";

type Publication = components["schemas"]["PublicationAnswer"];

type Props = { deckId: string; publication: Publication; graceDays: number; tagsMax: number };

export function PublishForm({ deckId, publication, graceDays, tagsMax }: Props) {
  const t = useTranslations("Publish");
  const errorText = useErrorText();
  const locale = useLocale();
  const router = useRouter();
  const names = new Intl.DisplayNames([locale], { type: "language" });
  const params = { path: { deck_id: deckId } };
  const proposed = publication.public
    ? (publication.language ?? "")
    : (LANGUAGES.find((code) => code === locale) ?? "");

  const { onSubmit, refusal } = useSend(async ({ currentTarget: form }) => {
    const data = new FormData(form);
    const tags = String(data.get("tags") ?? "")
      .split(",")
      .map((tag) => tag.trim())
      .filter(Boolean);
    const language = String(data.get("language") ?? "") || null;
    const refusal = await refused(
      browserApi.PUT("/api/decks/{deck_id}/publication", {
        params,
        body: { public_tags: tags, language },
      }),
    );
    if (refusal) return refusal;
    router.push(`/decks/${deckId}`);
    router.refresh();
  });

  async function makePrivate(later: boolean) {
    const refusal = await refused(
      browserApi.DELETE("/api/decks/{deck_id}/publication", {
        params: { ...params, query: { later } },
      }),
    );
    if (refusal) return refusal;
    router.push(`/decks/${deckId}`);
    router.refresh();
  }

  return (
    <div className="flex flex-col gap-6">
      <form onSubmit={onSubmit} noValidate className="flex flex-col items-start gap-3">
        {publication.public ? (
          <Message>{t("isPublic")}</Message>
        ) : (
          <Message kind="warning">{t("warning")}</Message>
        )}
        <PublicTagsField
          name="tags"
          label={t("publicTags")}
          hint={t("publicTagsHint", { most: tagsMax })}
          defaultValue={publication.public_tags.join(", ")}
          error={refusal && errorText(refusal)}
        />
        <SelectField name="language" label={t("language")} defaultValue={proposed}>
          <option value="">{t("noLanguage")}</option>
          {LANGUAGES.map((code) => (
            <option key={code} value={code}>
              {names.of(code)}
            </option>
          ))}
        </SelectField>
        <Button type="submit">{publication.public ? t("save") : t("publish")}</Button>
      </form>
      {publication.public && (
        <section className="flex flex-col items-start gap-3">
          <h2 className="text-xl">{t("private")}</h2>
          <p>{t("privateAbout")}</p>
          <div className="flex flex-wrap gap-3">
            <ConfirmButton
              label={t("privateLater", { days: graceDays })}
              variant="secondary"
              onConfirm={() => makePrivate(true)}
            >
              {t("privateLaterWarning", { days: graceDays })}
            </ConfirmButton>
            <ConfirmButton label={t("privateNow")} onConfirm={() => makePrivate(false)}>
              {t("privateNowWarning")}
            </ConfirmButton>
          </div>
        </section>
      )}
    </div>
  );
}
