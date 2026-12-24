import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { JoinPage } from "../join-page";

export async function generateMetadata(): Promise<Metadata> {
  return { title: (await getTranslations("Join"))("title") };
}

/** Le lien d'un groupe : la même page, avec le code déjà saisi. */
export default async function JoinWithCode({ params }: PageProps<"/join/[code]">) {
  return <JoinPage code={(await params).code} />;
}
