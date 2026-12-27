# Corrective work — s56-fix-undo-last-card

Source: issue [#128](https://github.com/FlorianCcj/learning-app/issues/128)
Source revision: updated at 2026-12-26T14:46:06Z
Retrieved at: 2026-12-26T14:55Z

> Execution brief for a defect, not product perimeter and not an intent.
> The tracker remains authoritative. Missing or conflicting requirements need human triage.

## Defect

Dans un deck qui n'a qu'une carte, la supprimer fait disparaître aussitôt le message « 1 carte supprimée. » et le bouton « Annuler la suppression ». La carte est perdue, alors que la fenêtre de confirmation annonce « Vous pourrez annuler pendant quelques secondes ».

**Reproduire** : créer un deck d'une carte, la supprimer, confirmer, chercher le bouton.

Vu à l'écran pendant #126, en 1280 et 375 px de large. Supprimer toutes les cartes d'un deck en une fois passe par le même code ; ce cas n'a pas encore été essayé.

## Acceptance criteria

- [x] AC1 — Quand je supprime la seule carte d'un deck, alors le message et le bouton « Annuler la suppression » restent à l'écran pendant le délai annoncé, et le bouton remet la carte. Passé ce délai, ils disparaissent.

## Complexity

1 : deux fichiers du site. Ni migration, ni nouvel écran, ni droit, ni contrat d'API, ni dépendance.

## Dependencies

s55-fix-undo-deletion (#126), fusionnée dans `dev`.

## Agentic notes

- **Hors de cette correction** : l'échec d'annulation muet quand deux suppressions se suivent (#129), dans le même composant.
