# ADR 050 — Révision à deux intervalles

- Status: proposed
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-50
- Completed or changed by: ADR 051, 057, 058, 059, 093, 094, 136

## Decision
Révision à deux intervalles (remplace D-41) : la progression est stockée par couple (utilisateur, carte à réviser) et porte deux intervalles. L'**intervalle global** (FSRS, D-12) dit quel jour la carte revient. L'**intervalle quotidien** dit quand elle revient dans la journée. Quand l'utilisateur demande lui-même une révision, c'est l'intervalle quotidien qui est modifié. L'utilisateur peut remettre à zéro l'intervalle quotidien. Si ce qu'il choisit de réviser présente 0 carte, l'intervalle quotidien de toutes les cartes choisies est remis à zéro et elles lui sont proposées : on peut donc réviser en avance. Ce qui fait avancer l'intervalle global reste à préciser (Q-12). Suspendre une carte vaut pour soi, ou pour tous ceux qui ont accès au deck (droit nécessaire : Q-13) ; une carte réactivée reprend sa progression. Remettre sa progression à zéro ne vaut que pour soi, et pour toutes les cartes à réviser qui en découlent. Inchangé : une carte « dans les deux sens » ou « à trous » donne plusieurs cartes à réviser ; pas de limite de cartes par jour ; on révise un deck, les cartes qui portent un label ou dont le deck le porte, ou d'un coup les decks ajoutés à ses révisions ; un deck public ou partagé n'y entre que si on l'ajoute. Complétée par D-51, D-58 (modes de révision, règle de l'intervalle global) et D-59 (droit de suspendre pour tous). Complétée aussi par D-93 (cartes nouvelles et retard) et D-94 (suivre un dossier). Complétée par D-136 (début de la journée).
