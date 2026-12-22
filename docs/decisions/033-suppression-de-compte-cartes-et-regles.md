# ADR 033 — Suppression de compte, cartes et règles

- Status: superseded by ADR 036
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-33

## Decision
Suppression de compte (RGPD, remplace D-30) : efface la progression et la présence de l'utilisateur dans les droits et les labels des autres. Pour chaque deck, label ou règle d'accès dont il est le créateur, le rôle passe, dans l'ordre : au propriétaire qu'il désigne ; sinon au plus ancien propriétaire ; sinon à l'utilisateur qui y a accès depuis le plus longtemps (pour un deck : droit direct ou par label, date d'obtention de l'accès actuel, hors lecture publique ; pour un label : ses modérateurs ; pour une règle : voir Q-7). Un objet auquel personne d'autre n'a accès est effacé. Les cartes suivent leur deck : elles passent à son créateur, ou sont effacées avec lui. Les copies faites par d'autres restent. Une seule confirmation, qui liste ce qui sera transmis, à qui, et ce qui sera effacé.
