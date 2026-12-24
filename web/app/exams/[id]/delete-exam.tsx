"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { ConfirmButton } from "@/components/ui/confirm";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";

export function DeleteExam({ examId }: { examId: string }) {
  const t = useTranslations("Exams");
  const router = useRouter();
  return (
    <div>
      <ConfirmButton
        variant="secondary"
        label={t("delete")}
        onConfirm={async () => {
          const params = { path: { exam_id: examId } };
          const refusal = await refused(browserApi.DELETE("/api/exams/{exam_id}", { params }));
          if (refusal) return refusal;
          router.replace("/review");
          router.refresh();
        }}
      >
        {t("deleteWarning")}
      </ConfirmButton>
    </div>
  );
}
