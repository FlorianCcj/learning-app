# ADR 157 — Transmission gelée pendant le délai d'annulation d'un compte

- Status: accepted
- Date: 2026-12-22
- Scope: story s35-show-deletion-elsewhere
- Number in the code and the docs: D-157

## Context
D-80 dit que rien n'est transmis pendant le délai d'annulation d'une suppression de compte. Elle ne dit pas ce que devient une demande de transmission envoyée avant par cette personne.

## Decision
Complète D-67 et D-80. La demande est gelée tant que son auteur peut annuler la suppression :
- elle reste visible, mais ne peut pas être acceptée ;
- son temps ne s'écoule pas : si l'auteur annule la suppression, il reste autant de jours qu'au moment du gel ;
- aucune personne suivante n'est sollicitée.

Si le compte est effacé, la demande laisse la place à la succession (D-38).

## Considered options
- Laisser la demande suivre son cours — écarté : le rôle partirait pendant le délai, et annuler ne rendrait pas tout.
- Annuler la demande — écarté : l'auteur qui change d'avis devrait la refaire.

## Consequences
La date limite affichée doit dire que la demande est en attente. Le passage quotidien ignore ces demandes.
