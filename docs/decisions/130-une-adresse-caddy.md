# ADR 130 — Une seule adresse, avec Caddy

- Status: superseded by ADR 143
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-130

## Decision
Une seule adresse pour le site et l'API : un service d'entrée (Caddy) envoie `/api` à l'API et le reste au site. Session en base, identifiant dans un cookie protégé, aucun jeton lisible par le navigateur. Remplace l'idée de faire relayer `/api` par Next.js : à l'essai, un fichier de 50 Mo y arrivait tronqué à 10 Mo, sans erreur.
