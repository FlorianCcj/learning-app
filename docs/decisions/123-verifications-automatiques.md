# ADR 123 — Vérifications automatiques

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-123

## Decision
Vérifications automatiques : `make check` (style, règles de sécurité du code, types, tests, build), `make test-stack` (stack Docker réelle) et `make security` (secrets, dépendances, Dockerfiles, images). Les mêmes commandes en local et dans GitHub Actions, sur chaque PR et chaque semaine. Une faille haute ou critique qui a un correctif bloque la PR. Chaque fonctionnalité arrive avec ses tests d'accès refusé. Les conteneurs tournent sans root.
