"use client";

import { useTranslations } from "next-intl";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Message } from "@/components/ui/message";
import { useErrorText } from "@/lib/use-error-text";
import { useAction } from "@/lib/use-send";

type Props = {
  codes: string[];
  /** Dit où les revoir : pour qui ne vient pas de son profil. */
  seeAgain?: boolean;
};

/** Les codes de secours, à copier, et ce qu'il faut savoir pour les garder (D-160). */
export function RecoveryCodes({ codes, seeAgain }: Props) {
  const t = useTranslations("RecoveryCodes");
  const app = useTranslations("App");
  const errorText = useErrorText();
  const [copied, setCopied] = useState(false);
  const { run: copy, refusal } = useAction(async () => {
    try {
      // L'app, pour s'y retrouver plus tard. Pas le compte : un papier perdu ne dit pas à qui il est.
      const title = t("copyTitle", { app: app("name") });
      await navigator.clipboard.writeText([title, ...codes].join("\n"));
    } catch {
      setCopied(false);
      return { code: "copy_failed", limit: 0 };
    }
    setCopied(true);
  });

  return (
    <section className="flex flex-col gap-5">
      <p>{t("about")}</p>
      <Card className="flex flex-col items-start gap-4">
        <ul className="grid w-full gap-x-6 gap-y-2 font-mono text-lg sm:grid-cols-2">
          {codes.map((code) => (
            <li key={code} className="whitespace-nowrap">
              {code}
            </li>
          ))}
        </ul>
        <div>
          <Button variant="secondary" onClick={copy}>
            {copied ? t("copied") : t("copy")}
          </Button>
          {/* Toujours là : un lecteur d'écran n'annonce que ce qui y change. Il ne dit pas que le
              bouton a changé de texte. */}
          <div role="status">
            {copied && (
              <>
                <span className="sr-only">{t("copied")}</span>
                <p className="mt-4">{t("pasteNow")}</p>
              </>
            )}
          </div>
        </div>
        {refusal && <Message kind="error">{errorText(refusal)}</Message>}
      </Card>
      <div className="flex flex-col gap-2">
        <p>{t("keep")}</p>
        <p className="text-sm text-muted">{t("several")}</p>
        {seeAgain && <p className="text-sm text-muted">{t("seeAgain")}</p>}
      </div>
      <Message kind="warning">{t("lost")}</Message>
    </section>
  );
}
