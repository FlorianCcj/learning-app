"use client";

import { useTranslations } from "next-intl";
import { useEffect, useRef, type ReactNode } from "react";
import { Screen } from "@/components/screen";
import { Button } from "@/components/ui/button";
import { Message } from "@/components/ui/message";
import { RecoveryCodes } from "./recovery-codes";

type Props = {
  /** Ce qui vient de se passer. */
  about: ReactNode;
  codes: string[];
  /** La page demandée au départ. */
  destination: string;
};

/** Les codes de secours, à la place du formulaire qui vient de les donner. */
export function CodesScreen({ about, codes, destination }: Props) {
  const t = useTranslations("RecoveryCodes");
  const account = useTranslations("Account");
  const nav = useTranslations("Nav");
  const title = useRef<HTMLHeadingElement>(null);
  useEffect(() => title.current?.focus(), []);
  // Une page entière : rien ne reste de la session d'avant. Et à la place de celle-ci : le bouton
  // « Précédent » du navigateur ne remontre pas les codes.
  const leave = (path: string) => window.location.replace(path);

  return (
    <Screen
      title={t("title")}
      titleRef={title}
      back={{ href: "/decks", label: nav("decks"), leave: () => leave("/decks") }}
    >
      <Message>{about}</Message>
      <RecoveryCodes codes={codes} seeAgain />
      <div>
        <Button onClick={() => leave(destination)}>{account("continue")}</Button>
      </div>
    </Screen>
  );
}
