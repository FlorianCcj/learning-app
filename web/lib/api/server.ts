import createClient from "openapi-fetch";
import type { paths } from "./schema";

/** Adresse de l'API vue du serveur du site. Lue à l'exécution, jamais envoyée au navigateur. */
export const apiUrl = () => process.env.API_URL || "http://localhost:8000";

/** Appels à l'API pendant le rendu d'une page. Chemins et réponses viennent du contrat (D-131). */
export const serverApi = () => createClient<paths>({ baseUrl: apiUrl(), cache: "no-store" });
