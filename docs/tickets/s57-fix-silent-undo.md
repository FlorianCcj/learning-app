# Corrective work — s57-fix-silent-undo

Source: issue [#129](https://github.com/FlorianCcj/learning-app/issues/129)
Source revision: updated at 2026-12-26T14:46:07Z
Retrieved at: 2026-12-26T16:59Z

> Execution brief for a defect, not product perimeter and not an intent.
> The tracker remains authoritative. Missing or conflicting requirements need human triage.

## Defect

J'annule la suppression de la carte A. Avant la réponse, je supprime la carte B. L'annulation de A échoue pendant que B propose encore « Annuler la suppression » : rien ne le dit, et A reste supprimée alors que je la crois revenue.

**Reproduire** : dans un deck de plusieurs cartes, réseau ralenti, supprimer A, cliquer sur « Annuler la suppression », supprimer B avant la réponse, puis couper le réseau pour que la demande de A échoue.

Vu à l'écran pendant #126 (constat M6 de sa revue).

## Acceptance criteria

- [x] AC1 — Quand l'annulation de A échoue alors que B a encore son bouton, alors l'échec de A s'affiche tout de suite, avec son code (D-150), et un bouton « Réessayer » qui remet A. B garde son message, son bouton et son délai.
- [x] AC2 — Quand l'API refuse de remettre A alors que B a encore son bouton (délai dépassé, par exemple), alors la raison s'affiche avec son code, et B garde son bouton.

AC2 n'est pas dans l'issue : même silence, trouvé en lisant le code, par un autre chemin.

## Complexity

2 : un composant et un texte nouveau en deux langues. Ni migration, ni nouvel écran, ni droit, ni contrat d'API, ni dépendance.

## Dependencies

s55-fix-undo-deletion (#126) et s56-fix-undo-last-card (#128), fusionnées dans `dev`.

## Agentic notes

- **Hors de cette correction** : le constat M7 de la revue de #126 (une action groupée refusée pour toutes les cartes retire l'annulation échouée affichée à la place principale).
