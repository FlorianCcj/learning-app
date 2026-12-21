"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { ButtonLink } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { attempt, type Refusal } from "@/lib/api/refusal";
import { useErrorText } from "@/lib/use-error-text";

/** Ouvrir le lien crée une session sans compte, que le navigateur garde (D-45). */
export function OpenLink({ token }: { token: string }) {
  const t = useTranslations("ReadingLinks");
  const errorText = useErrorText();
  const router = useRouter();
  const [refusal, setRefusal] = useState<Refusal>();

  useEffect(() => {
    void attempt(browserApi.POST("/api/reading-links/open", { body: { token } })).then(
      ({ data, refusal }) => {
        if (refusal) return setRefusal(refusal);
        router.replace(data.kind === "deck" ? `/decks/${data.id}` : `/labels/${data.id}`);
        router.refresh();
      },
    );
  }, [token, router]);

  if (!refusal) return <p role="status">{t("opening")}</p>;
  return (
    <>
      <Message kind="error">{errorText(refusal)}</Message>
      <div>
        <ButtonLink href="/">{t("home")}</ButtonLink>
      </div>
    </>
  );
}
