# ADR 126 — Base de données PostgreSQL

- Status: superseded by ADR 141
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-126

## Decision
Base de données : PostgreSQL 18, avec SQLAlchemy 2, Alembic pour les migrations et `psycopg` 3, en accès synchrone. La version 19 est trop récente pour démarrer dessus.
