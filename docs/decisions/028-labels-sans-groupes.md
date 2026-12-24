# ADR 028 — Les labels remplacent les groupes

- Status: proposed
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-28

## Context
Question ouverte Q-6 : Groupes et labels d'utilisateurs font presque la même chose : un ensemble de personnes, géré par des administrateurs ou des modérateurs, à qui on donne des droits.

Recommandation donnée avec la question : Fusionner : un groupe devient un label d'utilisateurs ; ses modérateurs jouent le rôle des administrateurs ; on partage un deck directement avec un label. Un seul concept, un seul calcul de droits.

## Decision
Labels et fin des groupes (tranche Q-6, remplace D-08 et D-15) : il n'y a plus de groupe ; un label posé sur des utilisateurs en tient lieu (porteurs = membres, modérateurs = administrateurs). Un label se pose sur une carte, un deck ou un utilisateur ; il a un créateur et des propriétaires comme un deck (D-21), et des modérateurs (D-20). On partage un deck ou une carte avec un utilisateur, ou avec tous les porteurs d'un label : le droit vaut pour chaque porteur tant qu'il porte le label. Les sujets d'une règle d'accès sont des labels. Droit effectif = le plus haut des droits directs, des droits donnés à ses labels, des règles d'accès et de la lecture publique. Un utilisateur voit les labels posés sur lui et peut se les retirer, ce qui ne fait que lui retirer des droits. Les tags de carte deviennent des labels : colonne de labels en CSV/TSV (complète D-09), tags Anki importés comme labels de l'importateur (complète D-10). On révise ou filtre par label. Complétée par D-37 (plus de règles d'accès).
