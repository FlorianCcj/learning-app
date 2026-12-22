# ADR 016 — Règles d'accès par labels

- Status: superseded by ADR 020
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-16

## Decision
Règles d'accès par labels : « sujets (label d'utilisateur ou groupe) ont le droit R (lecture, édition ou gestion, jamais propriétaire) sur les objets portant le label L ». Évaluées à chaque calcul de droit, donc dynamiques. Droit effectif = le plus haut des droits directs, de groupe, de règles et de la lecture publique (complète D-05). Chaque règle est plafonnée, objet par objet, au droit actuel de son auteur sur l'objet, calculé sans les règles de labels pour éviter les cycles. Seul le propriétaire d'un label (ou un administrateur du groupe propriétaire) le pose sur un utilisateur ou l'utilise comme sujet d'une règle.
