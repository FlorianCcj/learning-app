# ADR 101 — Réseau coupé pendant une session

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-101

## Context
Question ouverte Q-37 : Que se passe-t-il si le réseau coupe pendant une session ?

Recommandation donnée avec la question : Les cartes de la session sont déjà chargées ; les notes sont gardées sur l'appareil, puis renvoyées une seule fois chacune. Pas de mode hors ligne complet (D-34).

## Decision
Réseau coupé pendant une session (complète D-34, tranche Q-37) : les cartes de la session sont chargées au départ. Une note donnée sans réseau est gardée sur l'appareil, avec son heure, puis renvoyée au retour du réseau ; elle ne compte qu'une fois, même renvoyée deux fois. L'app dit que le réseau est coupé et combien de notes attendent. Pas de mode hors ligne complet.
