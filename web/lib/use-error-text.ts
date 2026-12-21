import { useTranslations } from "next-intl";
import { shownCode, type Refusal } from "./api/refusal";

/** Le texte d'une erreur, suivi de son code : on sait d'où elle vient (D-150). */
export function useErrorText() {
  const errors = useTranslations("Errors");
  const withCode = useTranslations("ErrorCode");
  return (refusal: Refusal) =>
    withCode("text", {
      text: errors(refusal.code, { limit: refusal.limit }),
      code: shownCode(refusal),
    });
}
