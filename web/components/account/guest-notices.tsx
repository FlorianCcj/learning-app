import { useTranslations } from "next-intl";
import { Message } from "@/components/ui/message";
import type { components } from "@/lib/api/schema";
import { OnceNotice } from "./once-notice";
import { SignInLink } from "./sign-in-link";

type Props = { guest: components["schemas"]["GuestLimitsAnswer"]; hasDecks: boolean };

/** À partir de cette part de la limite, le nombre de cartes s'affiche (D-77). */
const NEAR_LIMIT = 0.9;

/** Sans compte : ce qui peut faire perdre ses decks, et comment les garder (D-77). */
export function GuestNotices({ guest, hasDecks }: Props) {
  const t = useTranslations("Account");
  const near = guest.card_count >= guest.card_limit * NEAR_LIMIT;
  const urgent = guest.nearly_deleted || near;

  return (
    <>
      {guest.nearly_deleted && (
        <Message kind="warning">{t("nearlyDeleted", { days: guest.inactivity_days })}</Message>
      )}
      {near && (
        <Message kind="warning">
          {t("nearLimit", { count: guest.card_count, limit: guest.card_limit })}
        </Message>
      )}
      {urgent && (
        <div>
          <SignInLink />
        </div>
      )}
      {hasDecks && !urgent && <OnceNotice />}
    </>
  );
}
