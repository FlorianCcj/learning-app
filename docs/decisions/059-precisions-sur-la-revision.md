# ADR 059 — Annuler une note, finir une session, suspendre pour tous

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-59
- Completed or changed by: ADR 083, 105

## Context
Question ouverte Q-13 : Quel droit faut-il pour suspendre une carte pour tous (D-50), et peut-on la garder active pour soi ?

Recommandation donnée avec la question : Le droit d'édition sur la carte, comme pour modifier son contenu, aussi bien pour suspendre que pour réactiver. La carte affiche qui l'a suspendue. Pas d'exception personnelle : la copier suffit.

## Decision
Précisions sur la révision (complète D-50, D-57 et D-58, tranche Q-13) : pendant la session, un bouton annule la dernière note et rend à la carte ses intervalles d'avant. Sur mobile, les boutons de note font au moins 44 px de haut. La fin de session dit quand reviennent les prochaines cartes (« 8 cartes demain »). Une carte due par plusieurs chemins (son deck et un label) n'apparaît qu'une fois dans la session. Suspendre une carte pour tous, ou la réactiver pour tous, demande le droit de gestion sur la carte (le plus souvent hérité de son deck ; le créateur de la carte l'a aussi, D-21) ; la carte affiche qui l'a suspendue. Pas d'exception personnelle à une suspension pour tous : on peut copier la carte.
