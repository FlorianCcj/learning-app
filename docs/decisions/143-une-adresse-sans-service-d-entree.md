# ADR 143 — Une seule adresse, sans service d'entrée

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-143

## Decision
Une seule adresse pour le site et l'API, sans service d'entrée (remplace D-130) : Vercel envoie `/api` à l'API et le reste au site ; en local, Next.js s'en charge. La limite de 10 Mo de Next.js ne gêne plus, les fichiers faisant 4 Mo au plus. Session en base, identifiant dans un cookie protégé, aucun jeton lisible par le navigateur.
