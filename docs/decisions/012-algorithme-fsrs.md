# ADR 012 — Algorithme de révision : FSRS

- Status: accepted
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-12
- Completed or changed by: ADR 128

## Context
Question ouverte Q-1 : Algorithme de répétition espacée : FSRS ou SM-2 ?

Recommandation donnée avec la question : FSRS : c'est, à ma connaissance, l'algorithme par défaut d'Anki depuis la version 23.10, et une bibliothèque Python existe (`fsrs`). À vérifier au moment du TAD. SM-2 est plus simple mais moins précis.

## Decision
Algorithme de répétition espacée : FSRS (tranche Q-1). Les quatre notes de D-03 sont ses entrées. Version de l'algorithme et bibliothèque à confirmer dans le TAD. Complétée par D-128 (bibliothèque et réglages).
