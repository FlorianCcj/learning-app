# ADR 139 — Suivi de classe dans le temps

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-139

## Context
Question ouverte Q-47 : Que voit une personne qui enseigne de l'historique de ses élèves ? D-108 exclut les notes ; le 2026-12-20, il est demandé de garder un an d'historique, « par exemple pour une professeure ».

Recommandation donnée avec la question : L'évolution de chaque élève dans le temps, semaine par semaine (cartes acquises et fragiles), dans les limites de D-108 et D-115, sans le détail des notes. Montrer les notes demanderait de revoir l'information donnée aux élèves, souvent mineurs, et l'avis juridique.

## Decision
Suivi de classe dans le temps (complète D-108 et D-115, tranche Q-47) : la personne qui enseigne voit l'évolution de chaque élève, semaine par semaine (cartes nouvelles, fragiles et acquises), sur la durée de conservation de l'historique (D-138). Les notes ne sont pas affichées, API comprise. L'évolution commence à l'entrée de l'élève dans le groupe, moment où il est informé du suivi ; rien d'avant n'est montré. Les autres règles de D-108 et D-115 s'appliquent : decks du groupe seulement, arrêt du partage à tout moment, l'élève voit sa propre ligne.
