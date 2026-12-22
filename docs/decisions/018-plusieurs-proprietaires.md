# ADR 018 — Droits et plusieurs propriétaires

- Status: superseded by ADR 021
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-18

## Decision
Droits et propriétaires (remplace D-05) : lecture < édition < gestion < propriétaire, chacun incluant le précédent. Droit effectif d'un utilisateur = le plus haut de ses droits directs, de ceux de ses groupes et de la lecture si le deck est public (complété par D-20 pour les règles de labels). On délègue au plus son propre niveau ; seul un propriétaire ajoute un propriétaire. Un deck, un groupe et un label ont un ou plusieurs propriétaires, tous égaux : chacun peut supprimer l'objet, ajouter ou retirer un propriétaire, et renoncer à sa propriété. Le service refuse tout retrait ou rétrogradation qui laisserait zéro propriétaire ; la seule exception est la suppression de compte (D-19). Il n'y a plus de « transfert » : on ajoute un propriétaire, puis on se retire.
