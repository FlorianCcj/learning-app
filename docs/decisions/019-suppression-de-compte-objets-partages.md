# ADR 019 — Suppression de compte et objets partagés

- Status: superseded by ADR 022
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-19

## Decision
Suppression de compte (RGPD, remplace D-11) : efface la progression, les règles d'accès créées par l'utilisateur et sa présence dans les droits, groupes et labels des autres. Un deck, groupe ou label dont il est le seul propriétaire est effacé avec lui ; s'il a d'autres propriétaires, il reste. Les copies faites par d'autres restent. Une seule confirmation, qui liste ce qui sera effacé faute d'autre propriétaire.
