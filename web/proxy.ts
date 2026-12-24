import { NextResponse, type NextRequest } from "next/server";
import { apiUrl } from "./lib/api/server";

/** Une seule adresse pour le site et l'API (D-143). Sur Vercel, `vercel.json` s'en charge avant. */
function forwardToApi(request: NextRequest): NextResponse {
  const { pathname, search } = request.nextUrl;
  // Ici et non dans `rewrites` : Next.js y figerait l'adresse de l'API à la construction.
  const response = NextResponse.rewrite(new URL(pathname + search, apiUrl()));
  response.headers.set("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'");
  return response;
}

/** Seuls les scripts qui portent le code tiré pour cette page s'exécutent (D-132). */
function contentSecurityPolicy(nonce: string): string {
  // React n'utilise eval qu'en développement, pour ses messages d'erreur.
  const development = process.env.NODE_ENV === "development" ? " 'unsafe-eval'" : "";
  return [
    "default-src 'self'",
    `script-src 'self' 'nonce-${nonce}' 'strict-dynamic'${development}`,
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' blob: data:",
    "font-src 'self'",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
  ].join("; ");
}

export function proxy(request: NextRequest): NextResponse {
  if (request.nextUrl.pathname.startsWith("/api/")) return forwardToApi(request);

  const nonce = Buffer.from(crypto.getRandomValues(new Uint8Array(16))).toString("base64");
  const policy = contentSecurityPolicy(nonce);
  const headers = new Headers(request.headers);
  headers.set("x-nonce", nonce);
  headers.set("Content-Security-Policy", policy); // Next.js y lit le code pour ses propres scripts
  const response = NextResponse.next({ request: { headers } });
  response.headers.set("Content-Security-Policy", policy);
  return response;
}

// Tout sauf les fichiers. Les préchargements sont compris : le navigateur peut afficher
// une page préchargée, qui n'aurait alors aucune protection.
export const config = { matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"] };
