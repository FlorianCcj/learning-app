# ADR 103 — Matière, niveau et langue d'un deck public

- Status: superseded by ADR 110
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-103

## Context
Question ouverte Q-38 : Trouver un deck public : la recherche par nom suffit-elle (D-46) ?

Recommandation donnée avec la question : Ajouter à la publication une matière, un niveau et une langue, choisis dans des listes fixées par la configuration, et les filtres correspondants.

## Decision
Matière, niveau et langue d'un deck public (complète D-46 et D-71, tranche Q-38) : ces trois informations n'existaient pas ; elles sont demandées au moment de publier, et modifiables ensuite. Elles se choisissent dans des listes fixées par la configuration, avec une valeur « Autre ». Le catalogue se cherche par nom et se filtre par matière, niveau et langue. Un deck privé n'en a pas besoin. Complétée par D-109 (informations facultatives).
