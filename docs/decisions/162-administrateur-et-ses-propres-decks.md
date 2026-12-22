# ADR 162 — Un administrateur traite les signalements de ses propres decks

- Status: accepted
- Date: 2026-12-22
- Scope: framing
- Number in the code and the docs: D-162

## Context
D-151 cache à un administrateur les signalements des decks qu'il a créés : un autre s'en charge. Avec un seul administrateur (D-161), ils attendraient sans fin.

## Decision
Remplace D-151 et change D-73.
- Un administrateur voit et traite aussi les signalements des decks qu'il a créés : qui a signalé, le texte et les commentaires.
- Pour tous les autres, D-73 reste vraie : le créateur du deck ne sait jamais qui a signalé et ne voit ni le texte ni les commentaires.
- La personne qui signale en est informée avant d'envoyer.

## Considered options
- Garder D-151 et demander un deuxième administrateur — écarté : un seul doit suffire.
- Montrer le signalement sans dire qui l'a envoyé — non retenu : l'administrateur doit pouvoir répondre et juger de tout signalement de la même façon.

## Consequences
Un administrateur est juge de ses propres decks, et sait qui les a signalés. Le texte du formulaire, qui promet l'inverse, doit changer.
