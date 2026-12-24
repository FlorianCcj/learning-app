import { useTranslations } from "next-intl";
import Link from "next/link";
import { Message } from "@/components/ui/message";

/** Déjà connecté sur un écran fait pour qui ne l'est pas : après un rechargement, les codes
 * affichés ont disparu, et on croirait que le compte n'existe pas. */
export function SignedInNotice() {
  const t = useTranslations("RecoveryCodes");
  return (
    <Message>
      {t("signedIn")}{" "}
      <Link href="/me/profile/recovery-codes" className="font-semibold underline">
        {t("title")}
      </Link>
    </Message>
  );
}
