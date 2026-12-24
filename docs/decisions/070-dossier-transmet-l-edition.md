# ADR 070 — Un dossier transmet au plus l'édition

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-70

## Context
Question ouverte Q-8 : Que transmet un droit sur un label partagé aux objets qu'il contient ? Avec l'héritage actuel, la gestion du label donne la gestion de tous les decks rangés dedans (partager, rendre public) et l'édition du label mélange « ranger des decks » et « modifier les decks ».

Recommandation donnée avec la question : Proposée et non retenue en l'état : un label transmet au plus la lecture ou l'édition à son contenu ; lecture = voir le contenu, édition = modifier le contenu et y ranger ou en sortir des objets, gestion = partager le label lui-même. À reprendre.

## Decision
Ce qu'un dossier transmet à son contenu (complète D-39 et D-68, tranche Q-8) : au plus l'édition. **Lecture** du dossier : voir et réviser les decks et les cartes rangés dedans. **Édition** : modifier leurs cartes, y ranger et en sortir des objets. **Gestion, propriété ou création** du dossier : l'édition sur le contenu, et le partage du dossier lui-même, sans la gestion des objets rangés : ni les publier, ni les partager seuls, ni suspendre leurs cartes pour tous. Pour confier la gestion d'un deck, on la donne directement sur le deck. Le droit effectif reste le plus haut des droits obtenus par tous les chemins : le dossier n'enlève rien à un droit obtenu ailleurs.
