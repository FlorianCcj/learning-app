# ADR 013 — Export des données personnelles

- Status: superseded by ADR 025
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-13

## Context
Question ouverte Q-2 : Export des données (portabilité RGPD, article 20) : l'intention n'en parle pas.

Recommandation donnée avec la question : Ajouter en v1 un export de ses propres données (JSON ou CSV), sans aller jusqu'à l'export Anki.

## Decision
Export des données personnelles en v1 (tranche Q-2, portabilité RGPD) : decks possédés, cartes, médias, labels, progression, dans un format ouvert (JSON plus les fichiers médias, format exact dans le TAD). Pas d'export Anki.
