# ADR 021 — Créateur et propriétaires

- Status: proposed
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-21
- Completed or changed by: ADR 035, 042, 056, 067

## Decision
Créateur et propriétaires (remplace D-18) : droits sur un deck lecture < édition < gestion < propriétaire < créateur, chacun incluant le précédent ; l'édition ne supprime plus de carte. Un deck, une carte et un label ont exactement un créateur, toujours une personne : celui qui l'a créé, importé ou copié. Le créateur a tous les droits de propriétaire, ne peut être ni retiré ni rétrogradé, et ne quitte l'objet qu'en transmettant le rôle à un autre utilisateur (jamais un label ni un groupe) ; il devient alors simple propriétaire ou se retire. Le créateur d'une carte garde ses droits sur elle même s'il perd ses droits sur le deck. Suppression : un deck ou un label par son créateur seul ; une carte par son créateur ou par le créateur du deck. Propriétaires : autant qu'on veut, ajoutés par un propriétaire ; ils ne peuvent pas toucher au créateur. Les groupes n'ont pas de créateur : un ou plusieurs propriétaires, jamais aucun (en attente de Q-6 ; groupes supprimés par D-28). Droit effectif et délégation : inchangés (D-18, D-20). Complétée par D-37 (calcul des droits).
