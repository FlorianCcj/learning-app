import { getTranslations } from "next-intl/server";
import type { ReactNode } from "react";
import { getMe } from "@/app/decks/data";
import { SignInLink } from "@/components/account/sign-in-link";
import { Screen } from "@/components/screen";
import { AccessPanel } from "./access-panel";
import type { Target } from "./types";

type Props = {
  target: Target;
  /** L'adresse de la page, pour y revenir après la connexion. */
  page: string;
  back: { href: string; label: string };
  /** Ce que l'on partage, quand le titre ne suffit pas. */
  children?: ReactNode;
  /** Faux : ce qui empêche de partager est dit dans `children`. */
  canShare?: boolean;
  /** Un dossier : combien d'éléments s'ouvrent, à confirmer avant de partager (D-68). */
  confirm?: { items: number };
};

/** Partager demande un compte : sans lui, l'app propose de se connecter. */
export async function AccessScreen({
  target,
  page,
  back,
  children,
  canShare = true,
  confirm,
}: Props) {
  const [t, errors, { kind }] = await Promise.all([
    getTranslations("Access"),
    getTranslations("Errors"),
    getMe(),
  ]);
  return (
    <Screen title={t("title")} back={back}>
      {children}
      {kind !== "account" ? (
        <>
          <p>{errors("account_required", { limit: 0 })}</p>
          <div>
            <SignInLink destination={page} />
          </div>
        </>
      ) : (
        canShare && <AccessPanel target={target} confirm={confirm} />
      )}
    </Screen>
  );
}
