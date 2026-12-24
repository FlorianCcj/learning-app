import type messages from "../messages/fr.json";
import type { Locale } from "./locale";

// Une clé ou une langue inconnue est une erreur de type.
declare module "next-intl" {
  interface AppConfig {
    Locale: Locale;
    Messages: typeof messages;
  }
}
