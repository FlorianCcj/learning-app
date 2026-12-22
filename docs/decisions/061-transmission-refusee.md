# ADR 061 — Transmission refusée : retour au créateur

- Status: superseded by ADR 065
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-61

## Decision
Transmission du rôle de créateur (remplace D-43, complète D-21 et D-38) : le destinataire doit accepter. Délai d'acceptation réglé dans les réglages du deck ou du label par son créateur ou un propriétaire, un mois par défaut (valeur par défaut fixée par la configuration) ; une carte suit le délai de son deck. La demande dit ce que le rôle engage (seule personne à pouvoir supprimer, rôle qu'on ne quitte qu'en le transmettant) et donne la date limite. **Transmission volontaire** : le créateur garde son rôle tant que la personne n'a pas accepté, et peut annuler la demande. Refus ou délai dépassé : rien d'automatique ; le créateur garde son rôle, en est prévenu par une notification, et désigne quelqu'un d'autre s'il le veut. **Suppression de compte** : la succession de D-38 reste automatique, car le créateur n'est plus là pour choisir ; refus ou délai dépassé, le rôle est proposé au suivant. Pendant l'attente, l'objet garde ses propriétaires et ses droits, et personne ne peut le supprimer ; si la liste s'épuise sans acceptation, l'objet est effacé comme un objet sans autre accès.
