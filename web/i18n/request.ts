import { cookies, headers } from "next/headers";
import { getRequestConfig } from "next-intl/server";
import { chooseLocale, LOCALE_COOKIE } from "./locale";

// Lu par next-intl à chaque page (voir next.config.ts).
export default getRequestConfig(async () => {
  const locale = chooseLocale(
    (await cookies()).get(LOCALE_COOKIE)?.value,
    (await headers()).get("accept-language"),
  );
  return {
    locale,
    messages: (await import(`../messages/${locale}.json`)).default,
    // Sans fuseau, le serveur et le navigateur pourraient écrire deux dates différentes.
    timeZone: "UTC",
  };
});
