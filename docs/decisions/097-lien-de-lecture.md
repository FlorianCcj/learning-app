# ADR 097 — Lecture sans compte par un lien

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-97
- Completed or changed by: ADR 119, 137

## Context
Question ouverte Q-31 : Les élèves de moins de 15 ans ne peuvent ni créer de compte (D-89), ni lire un deck sans compte (D-46). Les laisse-t-on dehors ?

Recommandation donnée avec la question : Permettre de lire et réviser un deck sans compte, par un lien de lecture que crée une personne qui gère le deck ; la progression reste dans la session (D-45). À faire confirmer juridiquement. Autre voie, plus lourde : recueillir l'accord d'un parent.

## Decision
Lecture sans compte par un lien (complète D-45, D-46 et D-89, tranche Q-31) : une personne qui a la gestion d'un deck ou d'un dossier crée un lien de lecture. Toute personne qui a le lien lit et révise ces decks sans compte ; sa progression reste dans sa session (D-45) et passe sur son compte si elle en crée un. Le lien ne donne ni édition, ni partage, ni catalogue, ni groupe. Comme une invitation (D-95), il se limite en nombre d'utilisations ou en date, et se révoque. Aucun âge n'est demandé, aucune donnée personnelle n'est recueillie. Un réglage de l'instance permet de désactiver ces liens. À faire confirmer juridiquement avant la mise en production. Complétée par D-119 (ce que permet le lien).
