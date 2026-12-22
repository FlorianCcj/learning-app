# ADR 030 — Suppression de compte et succession du créateur

- Status: superseded by ADR 033
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-30

## Decision
Suppression de compte (RGPD, remplace D-22) : efface la progression, les règles d'accès créées par l'utilisateur et sa présence dans les droits et les labels des autres. Pour chaque deck ou label dont il est le créateur, le rôle passe, dans l'ordre : au propriétaire qu'il désigne ; sinon au plus ancien propriétaire ; sinon à l'utilisateur qui y a accès depuis le plus longtemps (pour un deck : droit direct ou par label, date d'obtention de l'accès actuel, hors lecture publique ; pour un label : ses modérateurs). Un objet auquel personne d'autre n'a accès est effacé. Une carte qu'il a créée passe au créateur de son deck, une fois celui-ci transmis. Les copies faites par d'autres restent. Une seule confirmation, qui liste ce qui sera transmis, à qui, et ce qui sera effacé.
