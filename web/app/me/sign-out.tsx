"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import { ratings } from "@/lib/review/ratings";
import { useAction } from "@/lib/use-send";
import { useErrorText } from "@/lib/use-error-text";

export function SignOut() {
  const t = useTranslations("Account");
  const errorText = useErrorText();
  const router = useRouter();
  const { run, refusal } = useAction(async () => {
    // Après, ces notes ne pourraient plus partir au nom de cette personne.
    await ratings.retry();
    if (ratings.state().waiting > 0) return { code: "network", limit: 0 };
    const refusal = await refused(browserApi.POST("/api/auth/sign-out"));
    if (refusal) return refusal;
    router.replace("/");
    // Aucune page déjà vue avec ce compte ne doit rester.
    router.refresh();
  });

  return (
    <>
      {refusal && <Message kind="error">{errorText(refusal)}</Message>}
      <div>
        <Button variant="secondary" onClick={run}>
          {t("signOut")}
        </Button>
      </div>
    </>
  );
}
