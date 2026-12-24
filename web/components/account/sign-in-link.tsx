import { useTranslations } from "next-intl";
import { ButtonLink } from "@/components/ui/button";

/** Mène à l'écran de connexion, qui sait comment on entre dans cette instance, puis revient. */
export function SignInLink({
  destination = "/decks",
  variant = "primary",
}: {
  destination?: string;
  variant?: "primary" | "secondary" | "ghost";
}) {
  const t = useTranslations("Account");
  return (
    <ButtonLink href={`/sign-in?next=${encodeURIComponent(destination)}`} variant={variant}>
      {t("signIn")}
    </ButtonLink>
  );
}
