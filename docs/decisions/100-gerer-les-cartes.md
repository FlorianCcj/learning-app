# ADR 100 — Gérer les cartes d'un deck

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-100
- Completed or changed by: ADR 104

## Context
Question ouverte Q-34 : Gérer les cartes d'un deck : rien n'est prévu pour chercher, supprimer, déplacer ou traiter plusieurs cartes à la fois.

Recommandation donnée avec la question : Une page de deck avec recherche, filtres et sélection multiple. Supprimer s'annule pendant quelques secondes. Déplacer une carte demande la gestion des deux decks et garde la progression de ceux qui ont accès aux deux.

## Decision
Gérer les cartes d'un deck (complète D-42, tranche Q-34) : la page d'un deck a une recherche dans le texte des cartes, des filtres (toutes, nouvelles, à échéance, suspendues) et une sélection multiple pour corriger, déplacer, étiqueter, suspendre ou supprimer. Chaque action garde ses droits : supprimer reste réservé au créateur de la carte ou du deck (D-21) ; les cartes refusées sont listées avec la raison. Une suppression s'annule pendant un court délai, fixé par la configuration. Déplacer demande la gestion des deux decks ; la carte garde son créateur, et la progression de ceux qui ont accès aux deux decks.
