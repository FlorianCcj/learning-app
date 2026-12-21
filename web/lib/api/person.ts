import createClient from "openapi-fetch";
import { cookies } from "next/headers";
import type { paths } from "./schema";
import { apiUrl } from "./server";

const SESSION_COOKIE = "session";

/** Appels à l'API au nom de la personne, pendant le rendu d'une page. Seul le cookie de session part. */
export async function personApi() {
  const session = (await cookies()).get(SESSION_COOKIE);
  return createClient<paths>({
    baseUrl: apiUrl(),
    cache: "no-store",
    headers: session && { cookie: `${SESSION_COOKIE}=${session.value}` },
  });
}
