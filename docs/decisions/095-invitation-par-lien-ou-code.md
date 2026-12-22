# ADR 095 — Invitation à un groupe par lien ou code

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-95
- Completed or changed by: ADR 112, 114, 121

## Context
Question ouverte Q-29 : Faire entrer une classe : la liste (D-88) suppose de connaître les pseudonymes ou les adresses. Ajouter un lien d'invitation dès la première version ?

Recommandation donnée avec la question : Oui : un lien ou un code court à afficher en classe, avec une date de péremption, révocable. Un modérateur valide les demandes, une par une ou en bloc.

## Decision
Invitation à un groupe par lien ou code (complète D-68 et D-88, tranche Q-29) : un propriétaire ou un modérateur crée un lien, avec un code court à afficher en classe. Il lui donne un nombre maximal d'utilisations, une date de péremption, ou les deux ; au moins l'un des deux est obligatoire. Le lien peut être révoqué à tout moment. La personne qui l'ouvre se connecte et demande à entrer ; un propriétaire ou un modérateur valide les demandes, une par une ou en bloc. Valeurs proposées par défaut fixées par la configuration. Modifiée par D-112 (validation au choix) et D-114 (lien créé après le groupe). Complétée par D-121 (demande refusée).
