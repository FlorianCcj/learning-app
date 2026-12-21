import createClient from "openapi-fetch";
import { cookies } from "next/headers";
import type { paths } from "./schema";
import { apiUrl } from "./server";

/** La session, et l'inscription en cours. Aucun autre cookie ne part. */
const COOKIES = ["session", "sign_in"];

/** Appels à l'API au nom de la personne, pendant le rendu d'une page. */
export async function personApi() {
  const known = await cookies();
  const sent = COOKIES.flatMap((name) => {
    const value = known.get(name)?.value;
    return value ? [`${name}=${value}`] : [];
  });
  return createClient<paths>({
    baseUrl: apiUrl(),
    cache: "no-store",
    headers: sent.length > 0 ? { cookie: sent.join("; ") } : undefined,
  });
}
