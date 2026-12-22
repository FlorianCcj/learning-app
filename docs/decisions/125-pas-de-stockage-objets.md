# ADR 125 — Pas de stockage d'objets en première version

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-125
- Completed or changed by: ADR 142

## Decision
Pas de stockage d'objets en première version (complète D-27, D-75 et D-49) : un fichier importé est lu puis supprimé tout de suite, avec ou sans compte ; seules les cartes lues attendent en base la confirmation de l'import. Un export est gardé en base jusqu'à son expiration. D-27 s'appliquera avec les images et les sons (P-3). Modifiée par D-142 (un export n'est plus gardé).
