import { connection } from "next/server";
import { describeVersions, type Version } from "./version";

const API_URL = process.env.API_URL || "http://localhost:8000";
const API_TIMEOUT_MS = 2000;

async function fetchApiVersion(): Promise<Version | null> {
  try {
    const response = await fetch(`${API_URL}/api/version`, {
      cache: "no-store",
      signal: AbortSignal.timeout(API_TIMEOUT_MS),
    });
    return response.ok ? await response.json() : null;
  } catch {
    return null;
  }
}

// À déplacer dans « Moi > Réglages » quand cet écran existera (D-122, CA-100).
export async function AppVersion() {
  await connection();
  const web: Version = {
    version: process.env.APP_VERSION || "dev",
    commit: process.env.APP_COMMIT || null,
  };
  return <>{describeVersions(web, await fetchApiVersion())}</>;
}
