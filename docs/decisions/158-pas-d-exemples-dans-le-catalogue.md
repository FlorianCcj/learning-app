# ADR 158 — Pas de cartes d'exemple dans la liste du catalogue

- Status: accepted
- Date: 2026-12-22
- Scope: story s43-public-deck-date
- Number in the code and the docs: D-158

## Context
D-71 demande que la fiche d'un deck public montre quelques cartes d'exemple avant de l'ajouter ou de le copier. La fiche est aujourd'hui la page du deck, qui montre toutes ses cartes à une personne connectée.

## Decision
Modifie D-71. La page du deck tient lieu de fiche, et ses cartes tiennent lieu d'exemples. La liste du catalogue n'en montre pas. Le nombre d'exemples n'est donc pas un réglage.

## Considered options
- Des exemples dans la liste du catalogue — écarté : la liste s'allonge, et la page du deck est à un clic.
- Une fiche à part, avec quelques exemples — écarté : un écran de plus qui montre moins que la page du deck.

## Consequences
Rien à coder pour les exemples. Si la page d'un deck public cesse un jour de montrer toutes ses cartes, la question se repose.
