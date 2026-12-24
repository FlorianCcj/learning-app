# ADR 140 — Hébergement de départ : Vercel et Turso

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-140

## Decision
Hébergement de départ (remplace D-135) : **Vercel** (offre gratuite Hobby) pour le site et l'API, **Turso** (offre gratuite) pour la base, tous deux en Irlande, pour commencer simplement. Réservé aux essais avec des comptes de test : l'offre gratuite de Vercel est limitée à un usage personnel ou non commercial, et ni l'une ni l'autre n'inclut de contrat de traitement des données (RGPD). Avant d'ouvrir à de vrais élèves : offres payantes avec ce contrat, ou un serveur en France (OVHcloud, environ 5 € HT par mois), sans changer le code. Comparaison dans le TAD.
