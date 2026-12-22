# ADR 051 — Correction mineure ou changement de sens

- Status: proposed
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-51
- Completed or changed by: ADR 104

## Decision
Deux types d'enregistrement d'une carte (remplace D-26) : quand le contenu d'une carte change, la personne qui la modifie choisit entre « correction mineure », qui garde la progression de chacun, et « changement de sens », qui la remet à zéro pour tous, elle comprise, sur toutes les cartes à réviser qui en découlent. L'app indique combien de personnes révisent la carte. Changer le type de la carte est toujours un changement de sens (D-49). Changer les labels, le deck ou les réglages ne remet rien à zéro. L'édition et ce choix se font dans une fenêtre par-dessus la page, pas sur une nouvelle page. Complétée aussi par D-104 (choix par défaut, plusieurs cartes).
