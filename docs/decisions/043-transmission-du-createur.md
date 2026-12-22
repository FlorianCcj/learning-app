# ADR 043 — Transmission du rôle de créateur

- Status: superseded by ADR 061
- Date: 2026-12-17
- Scope: framing
- Number in the code and the docs: D-43

## Decision
Transmission du rôle de créateur (complète D-21 et D-38) : le destinataire doit accepter. Délai d'acceptation réglé dans les réglages du deck ou du label par son créateur ou un propriétaire, un mois par défaut (valeur par défaut fixée par la configuration) ; une carte suit le délai de son deck. Refus ou délai dépassé : le rôle est proposé au suivant dans l'ordre de succession de D-38. Transmission volontaire : le créateur garde son rôle tant que personne n'a accepté. Suppression de compte : pendant l'attente, l'objet garde ses propriétaires et ses droits, et personne ne peut le supprimer ; si la liste s'épuise sans acceptation, l'objet est effacé comme un objet sans autre accès.
