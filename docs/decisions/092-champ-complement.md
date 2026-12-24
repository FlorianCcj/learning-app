# ADR 092 — Champ « Complément » des cartes à trous

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-92

## Context
Question ouverte Q-24 : Dans Anki, une note à trous a un second champ, affiché avec la réponse. Nos cartes à trous n'ont pas d'équivalent : qu'en faire à l'import ?

Recommandation donnée avec la question : Ajouter à nos cartes à trous un champ facultatif « Complément », affiché avec la réponse. Sinon, ce texte est perdu et signalé dans le rapport.

## Decision
Champ « Complément » (complète D-49 et D-91, tranche Q-24) : une carte à trous a un champ facultatif, en Markdown comme le reste de la carte, affiché avec la réponse et jamais avant. Il est commun à tous les trous de la carte. À l'import Anki, il reçoit le second champ de la note ; à l'export, il y retourne. Il fait partie du contenu de la carte : le modifier suit la règle « correction mineure / changement de sens » (D-51), et il compte pour reconnaître un doublon (D-76). Les cartes recto/verso n'en ont pas : une explication s'écrit dans le verso.
