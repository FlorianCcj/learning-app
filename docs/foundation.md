# Foundation — Learning App

> Codebase existante, contrôlée le 2026-12-22 sur la branche `chore/zero-to-prod`, à partir de `248e390`. Chaque ligne a été exécutée, sauf mention contraire.

| # | Check | Command | Result |
|---|---|---|---|
| 1 | Dependencies install from a clean checkout | `uv sync --locked`, `pnpm install --frozen-lockfile` (web, e2e) | exit 0, sur un dossier déjà installé ; un dossier neuf est prouvé par la CI de la PR 36 |
| 2 | Tests pass | `make check` (`check-api` et `check-web`) | exit 0 · API 814, site 67 |
| 3 | Type check | `pnpm --dir web typecheck` | exit 0 · site seulement : l'API n'a pas de vérificateur de types |
| 4 | Linter | dans `make check` : `ruff`, `import-linter`, `eslint` | exit 0 |
| 5 | Release build | `pnpm --dir web build`, dans `make check` | exit 0 |
| 6 | The product starts in its target environment | `make test-e2e`, `make test-stack` | exit 0 · 170 parcours dans un navigateur, 32 tests de la stack |
| 7 | Secrets ignored, example file documents every variable | `api/tests/test_config.py` vérifie `.env.example` | yes |
| 8 | Project commands match the repository | relues dans le `Makefile` et les `package.json` | yes |
| 9 | Project conventions describe the real code | reprises des consignes du projet | yes |
| 10 | Project profile filled | `AGENTS.local.md` | yes |
| 11 | Every structural choice has an ADR | D-01 à D-152 (`assets/archives/docs/DECISIONS.md`), puis `docs/decisions/` | 001 |
| 12 | Production, trigger, smoke test, rollback | `docs/deployment.md` | open points : rien n'est en ligne |
| 13 | Zone rules, indexed with the same paths | `../zero-to-prod/install.sh --check` | 6 zones, index cohérent ; pas de ligne `Anchor:`, chaque règle a une section « Comment vérifier » |

## Red items

- **3** : pas de vérification de types en Python. Non bloquant à ce jour ; à décider par la personne.
- **12** : `/ztp-ship` ne peut pas prouver une mise en production tant que les comptes ne sont pas créés.
- Hors liste : 30 des 151 critères et cas d'écran n'ont pas de test dans le navigateur (13 CA-xx et 17 écrans, `.claude/skills/e2e/scripts/couverture.py`), et une étiquette est inconnue (`@SB-partager-un-dossier`). Déjà vrai avant zero-to-prod.

Foundation status: verified with accepted red items
