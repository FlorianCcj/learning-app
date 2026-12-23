"use client";

import { useTranslations } from "next-intl";
import { useRef } from "react";
import { useRouter } from "next/navigation";
import { Card } from "@/components/ui/card";
import { ConfirmButton } from "@/components/ui/confirm";
import { SelectField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";

type Heirs = components["schemas"]["HeirsAnswer"];

type Props = { objects: Heirs[]; lastAdmin: boolean };

export function DeleteForm({ objects, lastAdmin }: Props) {
  const t = useTranslations("Deletion");
  const router = useRouter();
  const form = useRef<HTMLFormElement>(null);

  async function remove() {
    const chosen = form.current ? new FormData(form.current) : new FormData();
    const designated = Object.fromEntries(
      [...chosen.entries()].map(([key, value]) => [key, String(value)]),
    );
    const refusal = await refused(browserApi.PUT("/api/me/deletion", { body: { designated } }));
    if (refusal) return refusal;
    // La session est fermée partout : plus rien de ce compte ne doit rester à l'écran.
    router.replace("/");
    router.refresh();
  }

  const handed = objects.filter(({ heirs }) => heirs.length > 0);
  const erased = objects.filter(({ heirs }) => heirs.length === 0);
  return (
    <form
      ref={form}
      onSubmit={(event) => event.preventDefault()}
      className="flex flex-col gap-6"
    >
      {/* Prévenu, pas retenu : la suppression est acceptée (D-161). */}
      {lastAdmin && <Message kind="warning">{t("lastAdmin")}</Message>}
      {handed.length > 0 && (
        <section className="flex flex-col gap-3">
          <h2 className="text-xl">{t("handed")}</h2>
          <ul className="flex flex-col gap-3">
            {handed.map((object) => (
              <li key={object.id}>
                <Card className="flex flex-col gap-3 wrap-anywhere">
                  <span className="font-semibold">
                    {t(`kinds.${object.kind}`, { name: object.name })}
                  </span>
                  <SelectField
                    name={`${object.kind}:${object.id}`}
                    label={t("firstHeir")}
                    defaultValue={object.heirs[0]}
                  >
                    {object.heirs.map((heir) => (
                      <option key={heir} value={heir}>{`@${heir}`}</option>
                    ))}
                  </SelectField>
                </Card>
              </li>
            ))}
          </ul>
        </section>
      )}
      {erased.length > 0 && (
        <section className="flex flex-col gap-3">
          <h2 className="text-xl">{t("erased")}</h2>
          <ul className="list-disc pl-6">
            {erased.map((object) => (
              <li key={object.id} className="wrap-anywhere">
                {t(`kinds.${object.kind}`, { name: object.name })}
              </li>
            ))}
          </ul>
        </section>
      )}
      <div>
        <ConfirmButton label={t("confirm")} variant="danger" onConfirm={remove}>
          {lastAdmin ? (
            <div className="flex flex-col gap-3">
              <p>{t("warning")}</p>
              <p>{t("lastAdmin")}</p>
            </div>
          ) : (
            t("warning")
          )}
        </ConfirmButton>
      </div>
    </form>
  );
}
