# ADR 110 — Étiquettes publiques du catalogue

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-110
- Completed or changed by: ADR 111

## Context
Question ouverte Q-42 : Matière et niveau (D-103, D-109) : est-ce la même chose qu'un label ?

Recommandation donnée avec la question : Presque : les deux servent à classer. Mais un label a un créateur et sert soit à trier pour soi (étiquette), soit à donner accès (dossier) ; celui-ci est public et ne donne aucun droit. Remplacer les deux champs par des **mots-clés** facultatifs : « Maths », « 2nde », choisis dans une liste fixée par la configuration, visibles de tous, sans effet sur les droits. Un seul champ au lieu de deux, et le mot « étiquette » reste réservé au personnel (D-69).

## Decision
Étiquettes publiques (complète D-46, D-69 et D-71 ; remplace D-103 et D-109 ; tranche Q-42) : un deck public peut porter des étiquettes publiques, « Maths », « 2nde », « Voyage ». Elles sont facultatives, se choisissent à la publication et se modifient ensuite par qui a la gestion du deck. Elles viennent d'une liste fixée par la configuration, sans saisie libre, pour éviter les doublons et les abus. Tout utilisateur connecté les voit dans le catalogue et filtre avec, en plus de la recherche par nom ; plusieurs étiquettes se combinent. La langue du deck reste une information à part, facultative elle aussi, proposée d'après la langue de l'interface, avec son filtre. À l'écran, on écrit toujours « étiquette publique » en entier ; « étiquette » seule reste personnelle. Dans le modèle, une étiquette publique n'est pas un label : elle n'a ni créateur, ni partage, ni transmission, et ne donne aucun droit. Modifiée par D-111 : saisie libre, plus de liste fixée.
