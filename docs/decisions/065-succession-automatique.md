# ADR 065 — Transmission et succession automatique

- Status: superseded by ADR 067
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-65

## Decision
Transmission du rôle de créateur (remplace D-61, complète D-21 et D-38) : le destinataire doit accepter. Délai d'acceptation réglé dans les réglages du deck ou du label par son créateur ou un propriétaire, un mois par défaut (valeur par défaut fixée par la configuration) ; une carte suit le délai de son deck. La demande dit ce que le rôle engage (seule personne à pouvoir supprimer, rôle qu'on ne quitte qu'en le transmettant) et donne la date limite. Refus ou délai dépassé : le rôle est proposé automatiquement au suivant dans l'ordre de succession de D-38, pour une transmission volontaire comme pour une suppression de compte. **Transmission volontaire** : le créateur garde son rôle tant que personne n'a accepté ; il est prévenu à chaque refus ou délai dépassé, avec le pseudonyme de la personne suivante, et peut annuler la transmission à tout moment avant une acceptation. Si la liste s'épuise, il garde son rôle. **Suppression de compte** : pendant l'attente, l'objet garde ses propriétaires et ses droits, et personne ne peut le supprimer ; si la liste s'épuise, l'objet est effacé comme un objet sans autre accès.
