# Corrective work — s55-fix-undo-deletion

Source: issue [#126](https://github.com/FlorianCcj/learning-app/issues/126)
Source revision: updated at 2026-12-26T08:41:36Z
Retrieved at: 2026-12-26T09:54Z

> Execution brief for a defect, not product perimeter and not an intent.
> The tracker remains authoritative. Missing or conflicting requirements need human triage.

## Defect

Dans un deck, après la suppression d'une ou plusieurs cartes, le bouton « Annuler la suppression » :

- n'affiche rien si la demande échoue en entier (réseau coupé, trop de demandes) : les cartes restent supprimées, sans que la personne le sache ;
- envoie la demande deux fois sur un double clic : la seconde ne trouve plus rien à remettre, et l'écran peut annoncer un échec alors que les cartes sont revenues.

**Reproduire** : supprimer une carte, couper le réseau, cliquer sur « Annuler la suppression ».

## Acceptance criteria

- [x] AC1 — Quand « Annuler la suppression » échoue en entier, alors l'erreur s'affiche avec son code (D-150). Elle et le bouton restent à l'écran, même après le délai d'annulation, jusqu'à l'action suivante. Un nouvel essai qui aboutit remet la carte.
- [x] AC2 — Quand je double-clique sur « Annuler la suppression », alors une seule demande part, et l'écran annonce la carte remise, sans échec.

« Restent à l'écran après le délai » ne vient pas de l'issue : décidé par la personne à la validation du plan, le 2026-12-26.

## Complexity

1 : un seul composant du site. Ni migration, ni nouvel écran, ni droit, ni contrat d'API, ni dépendance.

## Dependencies

None

## Agentic notes

- **Hors de cette correction** : l'exception notée dans `.claude/rules/web.md` n'existe que dans la PR #125. Elle se retire une fois cette PR fusionnée.
