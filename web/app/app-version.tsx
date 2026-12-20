import { getTranslations } from "next-intl/server";
import { serverApi } from "@/lib/api/server";
import { describeVersions, type Version } from "./version";

const API_TIMEOUT_MS = 2000;

async function fetchApiVersion(): Promise<Version | null> {
  try {
    const { data } = await serverApi().GET("/api/version", {
      signal: AbortSignal.timeout(API_TIMEOUT_MS),
    });
    return data ?? null;
  } catch {
    return null;
  }
}

// À déplacer dans « Moi > Réglages » quand cet écran existera (D-122, CA-100).
export async function AppVersion() {
  const t = await getTranslations("App");
  const web: Version = {
    version: process.env.APP_VERSION || "dev",
    commit: process.env.APP_COMMIT || null,
  };
  return <>{t("version", { version: describeVersions(web, await fetchApiVersion()) })}</>;
}
