"use client";

import { useTranslations } from "next-intl";
import { Screen } from "@/components/screen";
import { Button } from "@/components/ui/button";

export default function Failure({ retry }: { error: unknown; retry: () => void }) {
  const t = useTranslations("Failure");

  return (
    <Screen title={t("title")}>
      <p>{t("explanation")}</p>
      <div>
        <Button onClick={() => retry()}>{t("retry")}</Button>
      </div>
    </Screen>
  );
}
