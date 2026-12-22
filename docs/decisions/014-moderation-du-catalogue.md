# ADR 014 — Modération du catalogue public

- Status: accepted
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-14
- Completed or changed by: ADR 054, 073, 161

## Context
Question ouverte Q-3 : Modération du catalogue public (contenu illicite, signalement).

Recommandation donnée avec la question : Signalement par les utilisateurs et retrait par un administrateur d'instance, ce qui demande un rôle d'administrateur d'instance que l'intention ne prévoit pas encore.

## Decision
Modération du catalogue public (tranche Q-3) : tout utilisateur connecté signale un deck public avec un motif ; un administrateur de l'instance traite les signalements et retire un deck du catalogue (le deck redevient privé, son propriétaire est prévenu dans l'app). Les administrateurs sont désignés par la configuration (variable d'environnement, liste d'identifiants Google, valeur réelle hors dépôt). C'est le seul rôle d'instance ; il ne donne aucun droit sur le contenu des decks privés. Complétée par D-73 (motifs, contestation, suivi d'un signalement).
