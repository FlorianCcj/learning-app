import { useTranslations } from "next-intl";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { GRADES } from "@/lib/review/types";

/** Une seule fois, avant la toute première révision (D-105). */
export function GradesExplained({ onUnderstood }: { onUnderstood: () => void }) {
  const t = useTranslations("Review");

  return (
    <>
      <p>{t("howItWorks")}</p>
      <Card>
        <dl className="grid grid-cols-[auto_1fr] gap-x-6 gap-y-2">
          {GRADES.map((grade) => (
            <div key={grade} className="contents">
              <dt className="font-semibold">{t(`grades.${grade}`)}</dt>
              <dd>{t(`meanings.${grade}`)}</dd>
            </div>
          ))}
        </dl>
      </Card>
      <div>
        <Button autoFocus onClick={onUnderstood}>
          {t("understood")}
        </Button>
      </div>
    </>
  );
}
