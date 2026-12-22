# ADR 005 — Niveaux de droits et propriétaire unique

- Status: superseded by ADR 018
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-05

## Decision
Droits : lecture < édition < gestion < propriétaire, chacun incluant le précédent. Droit effectif d'un utilisateur = le plus haut de ses droits directs, de ceux de ses groupes et de la lecture si le deck est public. Un gestionnaire délègue au plus son propre niveau ; un seul propriétaire par deck, seul à supprimer ou transférer.
