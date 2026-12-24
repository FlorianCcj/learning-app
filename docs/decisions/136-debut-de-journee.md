# ADR 136 — Début d'une journée de révision

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-136

## Context
Question ouverte Q-44 : À quelle heure commence une nouvelle journée de révision ?

Recommandation donnée avec la question : 4 h du matin, dans le fuseau du navigateur : réviser à minuit et demi compte encore pour la veille.

## Decision
Début d'une journée de révision (complète D-50 et D-58, tranche Q-44) : 2 h UTC, la même heure pour tout le monde, soit 3 h en France l'hiver et 4 h l'été. Réviser à minuit et demi compte encore pour la veille. L'heure se règle par la configuration, pour toute l'instance. L'app n'a pas à connaître le fuseau de la personne. Conséquence acceptée : loin de l'Europe, la journée change à une autre heure, par exemple en soirée sur le continent américain.
