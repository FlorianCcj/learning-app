"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { ConfirmButton } from "@/components/ui/confirm";
import { SelectField, TextAreaField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useAction, useSend } from "@/lib/use-send";

type Category = components["schemas"]["Category"];
const CATEGORIES: Category[] = ["illegal", "off_topic", "copyright", "other"];

/** Un texte envoyé, puis la page relue. Sert aux commentaires, à la contestation et au motif. */
function TextForm({
  label,
  submit,
  send,
}: {
  label: string;
  submit: string;
  send: (text: string) => ReturnType<typeof refused>;
}) {
  const errors = useTranslations("Errors");
  const router = useRouter();
  const { onSubmit, refusal } = useSend(async ({ currentTarget: form }) => {
    const text = String(new FormData(form).get("text") ?? "");
    const refusal = await send(text);
    if (refusal) return refusal;
    form.reset();
    router.refresh();
  });
  return (
    <form onSubmit={onSubmit} noValidate className="flex flex-col items-start gap-3">
      <TextAreaField
        name="text"
        label={label}
        required
        error={refusal && errors(refusal.code, { limit: refusal.limit })}
      />
      <Button type="submit" variant="secondary">
        {submit}
      </Button>
    </form>
  );
}

export function ReportForm({ deckId }: { deckId: string }) {
  const t = useTranslations("Reports");
  const errors = useTranslations("Errors");
  const router = useRouter();
  const { onSubmit, refusal } = useSend(async ({ currentTarget: form }) => {
    const data = new FormData(form);
    const refusal = await refused(
      browserApi.POST("/api/decks/{deck_id}/reports", {
        params: { path: { deck_id: deckId } },
        body: {
          category: String(data.get("category") ?? "") as Category,
          text: String(data.get("text") ?? ""),
        },
      }),
    );
    if (refusal) return refusal;
    router.push("/me/reports");
  });
  return (
    <form onSubmit={onSubmit} noValidate className="flex flex-col items-start gap-3">
      <Message>{t("private")}</Message>
      <SelectField name="category" label={t("category")} defaultValue="other">
        {CATEGORIES.map((value) => (
          <option key={value} value={value}>
            {t(`categories.${value}`)}
          </option>
        ))}
      </SelectField>
      <TextAreaField
        name="text"
        label={t("text")}
        required
        error={refusal && errors(refusal.code, { limit: refusal.limit })}
      />
      <Button type="submit">{t("send")}</Button>
    </form>
  );
}

export function CommentForm({
  reportId,
  admin = false,
}: {
  reportId: string;
  admin?: boolean;
}) {
  const t = useTranslations("Reports");
  return (
    <TextForm
      label={admin ? t("answer") : t("comment")}
      submit={admin ? t("sendAnswer") : t("sendComment")}
      send={(text) =>
        refused(
          browserApi.POST("/api/reports/{report_id}/comments", {
            params: { path: { report_id: reportId } },
            body: { text },
          }),
        )
      }
    />
  );
}

export function ContestForm({ deckId }: { deckId: string }) {
  const t = useTranslations("Reports");
  return (
    <TextForm
      label={t("contest")}
      submit={t("sendContest")}
      send={(text) =>
        refused(
          browserApi.POST("/api/decks/{deck_id}/removal/contest", {
            params: { path: { deck_id: deckId } },
            body: { text },
          }),
        )
      }
    />
  );
}

export function RemoveForm({ deckId }: { deckId: string }) {
  const t = useTranslations("Moderation");
  return (
    <TextForm
      label={t("reason")}
      submit={t("remove")}
      send={(text) =>
        refused(
          browserApi.POST("/api/moderation/decks/{deck_id}/removal", {
            params: { path: { deck_id: deckId } },
            body: { reason: text },
          }),
        )
      }
    />
  );
}

type State = components["schemas"]["State"];

export function StateButtons({ reportId, state }: { reportId: string; state: State }) {
  const t = useTranslations("Moderation");
  const router = useRouter();
  async function change(next: State) {
    const refusal = await refused(
      browserApi.PUT("/api/moderation/reports/{report_id}/state", {
        params: { path: { report_id: reportId } },
        body: { state: next },
      }),
    );
    if (refusal) return refusal;
    router.refresh();
  }
  const { run } = useAction(change);
  return (
    <div className="flex flex-wrap gap-3">
      {state === "sent" && (
        <Button variant="secondary" onClick={() => run("in_progress")}>
          {t("inProgress")}
        </Button>
      )}
      <ConfirmButton label={t("keep")} variant="secondary" onConfirm={() => change("done")}>
        {t("keepWarning")}
      </ConfirmButton>
    </div>
  );
}

export function AllowRepublish({ deckId }: { deckId: string }) {
  const t = useTranslations("Moderation");
  const router = useRouter();
  async function allow() {
    const refusal = await refused(
      browserApi.PUT("/api/moderation/decks/{deck_id}/republish", {
        params: { path: { deck_id: deckId } },
      }),
    );
    if (refusal) return refusal;
    router.refresh();
  }
  return (
    <ConfirmButton label={t("allow")} variant="secondary" onConfirm={allow}>
      {t("allowWarning")}
    </ConfirmButton>
  );
}
