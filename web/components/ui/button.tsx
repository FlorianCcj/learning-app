import Link from "next/link";
import type { ComponentProps, ReactNode } from "react";
import { Icon, type IconName } from "./icon";

const VARIANTS = {
  primary: "btn-primary",
  secondary: "btn-secondary",
  ghost: "btn-ghost",
  danger: "btn-danger",
} as const;

type Look = {
  /** `primary` : une seule par écran. `danger` : efface ou retire quelque chose. */
  variant?: keyof typeof VARIANTS;
  icon?: IconName;
};

const className = (variant: keyof typeof VARIANTS, added = "") =>
  `btn ${VARIANTS[variant]} ${added}`.trim();

// Un bouton dangereux a toujours une icône : la couleur seule ne le distingue pas (D-105).
function Content({ variant, icon, children }: Look & { children: ReactNode }) {
  const shown = icon ?? (variant === "danger" ? "warning" : undefined);
  return (
    <>
      {shown && <Icon name={shown} />}
      {children}
    </>
  );
}

/** Fait une action. Pour aller à une autre page : `ButtonLink`. */
export function Button({
  variant = "primary",
  icon,
  className: added,
  children,
  ...button
}: Look & ComponentProps<"button">) {
  return (
    // type="button" : sans lui, un bouton dans un formulaire l'envoie.
    <button type="button" {...button} className={className(variant, added)}>
      <Content variant={variant} icon={icon}>
        {children}
      </Content>
    </button>
  );
}

export function ButtonLink({
  variant = "primary",
  icon,
  className: added,
  children,
  ...link
}: Look & ComponentProps<typeof Link>) {
  return (
    <Link {...link} className={className(variant, added)}>
      <Content variant={variant} icon={icon}>
        {children}
      </Content>
    </Link>
  );
}

/** Télécharge un fichier fabriqué par l'API : un vrai lien, que le routeur du site ne suit pas. */
export function ButtonDownload({
  variant = "secondary",
  icon,
  className: added,
  children,
  ...link
}: Look & Omit<ComponentProps<"a">, "download"> & { href: string }) {
  return (
    <a {...link} download className={className(variant, added)}>
      <Content variant={variant} icon={icon}>
        {children}
      </Content>
    </a>
  );
}
