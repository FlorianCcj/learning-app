# ADR 093 — Cartes nouvelles et retard

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-93

## Context
Question ouverte Q-25 : La révision du jour ne propose que les cartes à échéance (D-58) : qui n'ouvre qu'elle ne voit jamais ses cartes nouvelles. Que faire ?

Recommandation donnée avec la question : À la fin de la révision du jour, proposer « Apprendre 10 nouvelles cartes », taille réglable. S'il n'y a que des nouvelles, le proposer tout de suite.

Question ouverte Q-26 : Comment reprendre après une absence, avec des centaines de cartes en retard ?

Recommandation donnée avec la question : Choisir la taille de la session (20, 50, tout), comme dans « Apprendre », en commençant par les cartes les plus près d'être oubliées. Ce n'est pas une limite par jour (D-50).

## Decision
Cartes nouvelles et retard (complète D-50 et D-58, tranche Q-25 et Q-26) : la révision du jour reste faite des cartes à échéance. À la fin, l'app propose « Apprendre 20 nouvelles cartes » ; ce nombre se règle (20 par défaut). S'il n'y a aucune carte à échéance, elle le propose tout de suite. Quand il y a beaucoup de cartes à échéance, on choisit la taille de la session (20, 50 ou tout) ; les cartes les plus près d'être oubliées passent d'abord, les autres restent à échéance. Ce n'est pas une limite par jour.
