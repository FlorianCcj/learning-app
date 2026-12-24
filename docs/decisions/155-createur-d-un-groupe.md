# ADR 155 — À qui passe le rôle de créateur d'un groupe

- Status: accepted
- Date: 2026-12-22
- Scope: story s38-transfer-group
- Number in the code and the docs: D-155

## Context
D-21, D-38 et D-67 règlent la transmission et la succession d'un deck ou d'un label. Pour un groupe, elles laissent trois questions : faut-il être membre pour recevoir le rôle, que devient un groupe sans propriétaire ni modérateur quand le compte de son créateur est effacé, et que faire de deux groupes du même nom.

## Decision
Complète D-38 et D-67.
- **Transmission** : le rôle se propose à tout compte, membre du groupe ou non. Accepter vaut accord pour entrer dans le groupe (D-116).
- **Succession** : l'ordre de D-38 s'applique en entier : propriétaire, modérateur, gestionnaire, éditeur, puis lecteur, le plus ancien d'abord. Dans un groupe, un simple membre compte comme lecteur, et son ancienneté est sa date d'entrée. Le groupe n'est effacé que si personne d'autre n'y est, ou si personne n'accepte.
- **Nom** : une personne qui a déjà créé un groupe du même nom renomme l'un des deux avant d'accepter.

## Considered options
- Réserver la transmission aux membres — écarté : la personne qui reprend une classe n'y est pas forcément déjà.
- Effacer un groupe sans propriétaire ni modérateur — écarté : ses membres perdraient leurs accès alors que l'un d'eux peut le reprendre.
- Ajouter un numéro au nom en double — écarté : la personne ne reconnaîtrait plus son groupe.

## Consequences
Un simple membre, un élève par exemple, peut se voir proposer un groupe. Il peut refuser. S'il accepte, il voit les noms que les membres montrent aux responsables (D-66, D-96), mais pas le suivi tant qu'il n'a pas déclaré enseigner, ce qui prévient les membres (D-108, D-115).
