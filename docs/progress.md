# Avancement · Learning App

Statuts : `fait` · `partiel` · `à faire` · `sans objet`. Le tableau se met à jour sur place.

| N° | Phase | Statut | Date | Preuve |
|----|-------|--------|------|--------|
| 1 | Intention | fait | 2026-12-20 | `docs/INTENT.md` : 5 sections, 100 critères numérotés, dont 2 « plus tard » |
| 2 | Outils, dépôt, CLAUDE.md | partiel | | Dépôt, branches `dev` et `main`, `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`. Manque : commande de test, CI |
| 3 | CDC / TAD / CDR | à faire | | Intention et `docs/DECISIONS.md` seulement |
| 4 | Architecture, design system, règles | partiel | | Thèmes (D-48, `web/app/themes.css`) et storyboards. Manque : couches, tests, règles adaptées au projet |
| 5 | Découpage en lots | à faire | | Pas de `lots.md` |
| 6 | Lots | à faire | | |
| 7 | Revue et sécurité | à faire | | Revue UX des storyboards faite (`docs/revues-ux/`) |
| 8 | Production | à faire | | |

## Changelog

Entrée la plus récente en premier. Une entrée passée ne se réécrit pas.

### 2026-12-20 · Reprise du projet et phase 1, intention

- Fait : intention relue et complétée. Aucune question ouverte ne bloque la suite ; Q-5 (stockage) est reportée.
- Décision : D-93 à D-122, voir `docs/DECISIONS.md`.
- À faire confirmer juridiquement avant la mise en production : lien de lecture sans compte (D-97), suivi de classe et progression partagée par défaut pour des mineurs (D-108, D-115).
- Commit / PR : branche `feat/spec-and-themes`, PR vers `dev` à ouvrir.
