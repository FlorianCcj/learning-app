# ADR 038 — Suppression de compte et ordre de succession

- Status: proposed
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-38
- Completed or changed by: ADR 067, 080, 155

## Decision
Suppression de compte (RGPD, remplace D-36) : efface la progression et la présence de l'utilisateur dans les droits et les labels des autres. Pour chaque deck dont il est le créateur, le rôle passe, dans l'ordre : au propriétaire qu'il désigne ; sinon au plus ancien propriétaire ; sinon à l'utilisateur qui y a accès depuis le plus longtemps (droit direct ou par label, date d'obtention de l'accès actuel, hors lecture publique). Pour chaque label : au propriétaire qu'il désigne ; sinon au plus ancien propriétaire, puis modérateur, puis gestionnaire, puis éditeur, puis lecteur du label (ordre retenu pour les règles en D-36, repris pour les labels qui les remplacent). « Plus ancien » = date d'obtention du rôle ou du droit. Un deck ou un label auquel personne d'autre n'a accès est effacé. Les cartes suivent leur deck : elles passent à son créateur, ou sont effacées avec lui. Les copies faites par d'autres restent. Une seule confirmation, qui liste ce qui sera transmis, à qui, et ce qui sera effacé. Complétée par D-67 et D-80 (délai d'annulation, affichage).
