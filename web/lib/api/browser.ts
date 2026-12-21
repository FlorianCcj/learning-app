import createClient from "openapi-fetch";
import type { paths } from "./schema";

/** Appels à l'API depuis le navigateur, à la même adresse que le site (D-143). */
export const browserApi = createClient<paths>();
