import { useTranslations } from "next-intl";

/**
 * Part vers Google, puis revient. Un lien ordinaire et non `Link` : Next.js chargerait l'adresse
 * à l'avance, sans que personne ait cliqué.
 */
export function SignInLink({
  destination = "/decks",
  variant = "primary",
}: {
  destination?: string;
  variant?: "primary" | "secondary" | "ghost";
}) {
  const t = useTranslations("Account");
  return (
    <a
      href={`/api/auth/start?next=${encodeURIComponent(destination)}`}
      className={`btn btn-${variant}`}
    >
      {t("signIn")}
    </a>
  );
}
