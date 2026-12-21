"use client";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { focusProfile, ProfileFields, readProfile } from "@/components/account/profile-fields";
import { Button } from "@/components/ui/button";
import { browserApi } from "@/lib/api/browser";
import { refused } from "@/lib/api/refusal";
import type { components } from "@/lib/api/schema";
import { useSend } from "@/lib/use-send";

type Props = { profile: components["schemas"]["ProfileAnswer"]; maxChars: number };

export function ProfileForm({ profile, maxChars }: Props) {
  const t = useTranslations("Profile");
  const router = useRouter();
  const { onSubmit, refusal } = useSend(async ({ currentTarget: form }) => {
    const refusal = await refused(
      browserApi.PUT("/api/me/profile", { body: readProfile(form) }),
    );
    if (refusal) {
      focusProfile(form, refusal);
      return refusal;
    }
    router.push("/me");
    router.refresh();
  });

  return (
    <form onSubmit={onSubmit} noValidate className="flex flex-col gap-5">
      <ProfileFields refusal={refusal} maxChars={maxChars} current={profile} />
      <div>
        <Button type="submit">{t("save")}</Button>
      </div>
    </form>
  );
}
