import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { redirect } from "next/navigation";
import { getInstance, getMe } from "@/app/decks/data";
import { AccountCodes } from "./account-codes";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("RecoveryCodes"))("title") };
}

export default async function RecoveryCodesPage() {
  const [{ profile }, instance] = await Promise.all([getMe(), getInstance()]);
  if (!profile) redirect("/me");
  if (!profile.has_password || !instance.password_sign_in) redirect("/me/profile");

  return <AccountCodes />;
}
