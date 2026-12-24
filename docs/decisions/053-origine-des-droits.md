# ADR 053 — Origine des droits et cartes partagées

- Status: proposed
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-53
- Completed or changed by: ADR 062

## Decision
Origine des droits et cartes partagées (complète D-39 et D-42) : la liste des accès d'un objet montre aussi les droits hérités d'un parent, avec leur origine. Pour une carte : le droit direct, celui qui vient de son deck, celui qui vient d'un label. Le droit effectif reste le plus haut. Un groupe y tient sur une ligne ; ses membres ne sont visibles que selon D-44. Les cartes partagées une à une apparaissent dans un deck virtuel « Cartes partagées avec moi », que l'on ajoute à ses révisions comme un deck.
