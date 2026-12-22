# ADR 127 — Calcul des droits par notre propre code

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-127

## Decision
Calcul des droits (complète D-39) : par notre propre code, sans service externe. Un label ne contient pas de label : les chemins ont donc une longueur bornée. Une requête lit les chemins, une fonction pure décide ; la même sert pour un objet et pour une liste.
