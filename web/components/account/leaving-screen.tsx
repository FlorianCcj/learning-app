"use client";

import { useLocale, useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { SignOut } from "@/app/me/sign-out";
import { Button } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import { useAction } from "@/lib/use-send";

/** Le compte est en cours de suppression : rien d'autre n'est ouvert que l'annulation (D-80). */
export function LeavingScreen({ eraseAt }: { eraseAt: string }) {
  const t = useTranslations("Deletion");
  const errors = useTranslations("Errors");
  const locale = useLocale();
  const router = useRouter();
  const { run, refusal } = useAction(async () => {
    const refusal = await refused(browserApi.DELETE("/api/me/deletion"));
    if (refusal) return refusal;
    router.refresh();
  });
  const date = new Intl.DateTimeFormat(locale, { dateStyle: "long" }).format(new Date(eraseAt));
  return (
    <main className="mx-auto flex w-full max-w-3xl flex-1 flex-col gap-6 px-4 py-8 sm:px-6">
      <h1 className="font-head text-3xl">{t("pending")}</h1>
      <p>{t("pendingAbout", { date })}</p>
      {refusal && (
        <Message kind="error">{errors(refusal.code, { limit: refusal.limit })}</Message>
      )}
      <div>
        <Button onClick={run}>{t("cancel")}</Button>
      </div>
      <SignOut />
    </main>
  );
}
