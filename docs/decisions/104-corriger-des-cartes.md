# ADR 104 — Corriger une ou plusieurs cartes

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-104

## Context
Question ouverte Q-39 : Corriger beaucoup de cartes : faut-il demander « correction mineure ou changement de sens » dans une seconde fenêtre à chaque fois (D-51) ?

Recommandation donnée avec la question : Mettre le choix dans la fenêtre de modification, sur « correction mineure » par défaut.

## Decision
Corriger une ou plusieurs cartes (complète D-51 et D-100, tranche Q-39) : le choix entre « changement de sens » et « correction mineure » est dans la fenêtre de modification, sans seconde fenêtre. **« Changement de sens » est choisi par défaut.** La fenêtre rappelle toujours l'effet avant d'enregistrer : « 28 personnes repartiront de zéro » ou « chacun garde sa progression ». On peut corriger plusieurs cartes d'un coup, avec un seul enregistrement ; le choix vaut pour toutes et se change carte par carte. Seules les cartes dont le contenu a changé sont concernées.
