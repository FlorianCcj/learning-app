# ADR 022 — Suppression de compte et rôle de créateur

- Status: superseded by ADR 030
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-22

## Decision
Suppression de compte (RGPD, remplace D-19) : efface la progression, les règles d'accès créées par l'utilisateur et sa présence dans les droits, groupes et labels des autres. Pour chaque objet dont il est le créateur, le rôle passe au propriétaire qu'il désigne, sinon au plus ancien propriétaire ; un objet sans autre propriétaire est effacé. Une carte qu'il a créée dans le deck d'un autre passe au créateur du deck. Les copies faites par d'autres restent. Une seule confirmation, qui liste ce qui sera transmis et ce qui sera effacé.
