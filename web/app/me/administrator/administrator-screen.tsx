"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { Screen } from "@/components/screen";
import { Button, ButtonLink } from "@/components/ui/button";
import { TextField } from "@/components/ui/field";
import { Message } from "@/components/ui/message";
import { browserApi } from "@/lib/api/browser";
import { fieldOf, refused } from "@/lib/api/refusal";
import { useErrorText } from "@/lib/use-error-text";
import { useSend } from "@/lib/use-send";

type Props = { pseudonym: string; admin: boolean };

/** Le code d'installation donne le rôle au compte affiché (D-161). */
export function AdministratorScreen({ pseudonym, admin }: Props) {
  const t = useTranslations("Administrator");
  const nav = useTranslations("Nav");
  const title = useRef<HTMLHeadingElement>(null);
  const [adminAtFirst] = useState(admin);
  // Le compte accepté, et non un simple oui : un autre peut se connecter dans un autre onglet.
  const [accepted, setAccepted] = useState<string>();
  const done = admin || accepted === pseudonym;
  // Le formulaire disparaît, et le focus du clavier avec lui.
  useEffect(() => {
    if (done && !adminAtFirst) title.current?.focus();
  }, [done, adminAtFirst]);

  return (
    <Screen title={t("title")} back={{ href: "/me", label: nav("me") }} titleRef={title}>
      {!done && <CodeForm pseudonym={pseudonym} onAccepted={() => setAccepted(pseudonym)} />}
      {/* Toujours là : un lecteur d'écran n'annonce que ce qui y change. */}
      <div role="status" className="wrap-anywhere">
        {done && <Message>{t("done", { name: pseudonym })}</Message>}
      </div>
      {done && (
        <>
          <p>{t("removeCode")}</p>
          <div>
            <ButtonLink href="/moderation">{t("open")}</ButtonLink>
          </div>
        </>
      )}
    </Screen>
  );
}

function CodeForm({ pseudonym, onAccepted }: { pseudonym: string; onAccepted: () => void }) {
  const t = useTranslations("Administrator");
  const errorText = useErrorText();
  const router = useRouter();
  const { onSubmit, refusal } = useSend(async ({ currentTarget: form }) => {
    const input = form.elements.namedItem("install_code") as HTMLInputElement;
    const body = { pseudonym, install_code: input.value };
    const refusal = await refused(browserApi.POST("/api/me/administrator", { body }));
    // Déjà administrateur : la réponse d'avant s'était perdue.
    if (!refusal || refusal.code === "already_admin") {
      onAccepted();
      // « Moi » montre alors « Modération ».
      router.refresh();
      return;
    }
    // Le compte affiché n'est plus le bon, ou il n'y en a plus.
    if (refusal.code === "account_changed" || refusal.code === "account_required") router.refresh();
    if (fieldOf(refusal, ["install_code"])) input.focus();
    else form.scrollIntoView();
    return refusal;
  });
  const error = refusal && errorText(refusal);
  const inField = fieldOf(refusal, ["install_code"]);

  return (
    <>
      <p>{t("about")}</p>
      <div className="wrap-anywhere">
        <Message>{t("whoGetsIt", { name: pseudonym })}</Message>
      </div>
      {/* method="post" : envoyé avant que la page soit prête, le code n'ira pas dans l'adresse. */}
      <form onSubmit={onSubmit} method="post" noValidate className="flex flex-col gap-5">
        {error && !inField && <Message kind="error">{error}</Message>}
        {/* En clair : un champ de mot de passe ferait proposer de remplacer celui du compte. */}
        <TextField
          name="install_code"
          label={t("code")}
          hint={t("aboutCode")}
          autoComplete="off"
          autoCapitalize="none"
          autoCorrect="off"
          spellCheck={false}
          error={inField && error}
        />
        <div>
          <Button type="submit">{t("title")}</Button>
        </div>
      </form>
    </>
  );
}
