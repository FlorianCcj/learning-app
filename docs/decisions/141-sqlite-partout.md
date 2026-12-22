# ADR 141 — Base de données : SQLite partout

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-141
- Completed or changed by: ADR 144

## Decision
Base de données (remplace D-126) : SQLite partout. Turso sur Vercel, un simple fichier en local, dans la CI et, plus tard, sur un serveur. Toujours SQLAlchemy 2 et Alembic, en accès synchrone. Essayé le 2026-12-20 : mêmes résultats des deux côtés pour les transactions, les clés étrangères, les entrées simultanées et les migrations. Risque connu : le connecteur SQLAlchemy de Turso n'a pas été mis à jour depuis mai 2025 et ne gère pas Python 3.14 sans un petit adaptateur ; il est isolé dans un seul fichier.
