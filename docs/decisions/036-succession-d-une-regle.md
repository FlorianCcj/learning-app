# ADR 036 — Suppression de compte et succession d'une règle

- Status: superseded by ADR 038
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-36

## Context
Question ouverte Q-7 : Règle d'accès sans autre propriétaire, à la suppression du compte de son créateur : qui « y a accès » ? Et le nouveau créateur doit-il être propriétaire du label des sujets, seul autorisé à s'en servir dans une règle (D-20) ?

Recommandation donnée avec la question : Passer la règle au plus ancien propriétaire du label des sujets ; sinon l'effacer.

## Decision
Suppression de compte (RGPD, tranche Q-7, remplace D-33) : efface la progression et la présence de l'utilisateur dans les droits et les labels des autres. Pour chaque deck ou label dont il est le créateur, le rôle passe, dans l'ordre : au propriétaire qu'il désigne ; sinon au plus ancien propriétaire ; sinon à l'utilisateur qui y a accès depuis le plus longtemps (pour un deck : droit direct ou par label, date d'obtention de l'accès actuel, hors lecture publique ; pour un label : ses modérateurs). Un deck ou un label auquel personne d'autre n'a accès est effacé. Pour une règle d'accès : au propriétaire qu'il désigne ; sinon au plus ancien propriétaire de la règle ; sinon au plus ancien propriétaire du label des sujets ; sinon à son plus ancien modérateur ; sinon au plus ancien gestionnaire, puis éditeur, puis lecteur des decks qui portent le label des objets ; une règle n'est effacée que si personne ne remplit ces conditions. « Plus ancien » = date d'obtention du rôle ou du droit. Le nouveau créateur d'une règle la garde même s'il n'est pas propriétaire du label des sujets (exception à D-20, limitée à la succession) ; le plafond se recalcule sur ses droits (D-32). Les cartes suivent leur deck : elles passent à son créateur, ou sont effacées avec lui. Les copies faites par d'autres restent. Une seule confirmation, qui liste ce qui sera transmis, à qui, et ce qui sera effacé.
