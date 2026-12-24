# ADR 067 — Transmission : la personne suivante est d'abord indiquée au créateur

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-67
- Completed or changed by: ADR 080, 154, 155, 157

## Decision
Transmission du rôle de créateur (remplace D-65, complète D-21 et D-38) : le destinataire doit accepter. Délai d'acceptation réglé dans les réglages du deck ou du label par son créateur ou un propriétaire, un mois par défaut (valeur par défaut fixée par la configuration) ; une carte suit le délai de son deck. La demande dit ce que le rôle engage (seule personne à pouvoir supprimer, rôle qu'on ne quitte qu'en le transmettant) et donne la date limite. **Transmission volontaire** : en cas de refus ou de délai dépassé, l'app indique au créateur la personne préconisée, c'est-à-dire la suivante dans l'ordre de succession de D-38. Il peut la confirmer, en choisir une autre ou annuler la transmission. Sans réponse de sa part dans un délai fixé par la configuration (valeur par défaut dans le TAD), le rôle est proposé automatiquement à la personne préconisée, qui doit accepter elle aussi. Le créateur garde son rôle et peut annuler tant que personne n'a accepté ; si la liste s'épuise, il le garde. **Suppression de compte** : le créateur n'est plus là pour répondre, le rôle est donc proposé tout de suite au suivant. Pendant l'attente, l'objet garde ses propriétaires et ses droits, et personne ne peut le supprimer ; si la liste s'épuise, l'objet est effacé comme un objet sans autre accès.
