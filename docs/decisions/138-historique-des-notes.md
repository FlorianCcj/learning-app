# ADR 138 — Historique des notes

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-138

## Context
Question ouverte Q-46 : Combien de temps garder l'historique des notes ? Il sert à annuler une note et à ne pas la compter deux fois.

Recommandation donnée avec la question : 90 jours. Plus long permettrait un jour d'ajuster le rythme à chaque personne, mais garde plus de données personnelles.

## Decision
Historique des notes (tranche Q-46) : gardé 365 jours par compte, durée fixée par la configuration, effacé avec le compte. Cette durée est au moins égale à celle des notes renvoyées après une coupure, sans quoi une note pourrait compter deux fois. Ce qu'en voit une personne qui enseigne : D-139.
