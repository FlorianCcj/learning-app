# ADR 079 — Types de notifications

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-79
- Completed or changed by: ADR 106, 117, 118, 142, 160

## Context
Question ouverte Q-14 : Quels types de notifications (D-54), et lesquels ne se désactivent pas ?

Recommandation donnée avec la question : Partage reçu, accès perdu, deck supprimé, ajout à un groupe, carte remise à zéro ou suspendue pour tous, signalement traité : réglables, activés par défaut. Transmission du rôle de créateur à accepter et retrait du catalogue : toujours affichés.

## Decision
Types de notifications (complète D-54, tranche Q-14) : réglables et activés par défaut : partage reçu, accès perdu, deck supprimé, deck public qui redevient privé, ajout à un groupe, carte remise à zéro ou suspendue pour tous, deck publié par quelqu'un d'autre, suivi d'un signalement, import terminé, export prêt, erreur signalée dans une carte (D-106). Toujours affichés, non désactivables : tout ce qui concerne la transmission du rôle de créateur (demande, refus, personne préconisée) et le retrait d'un deck du catalogue (motif, contestation). Aussi toujours affichée : l'activation du suivi de classe (D-115). « Ajout à un groupe » devient « invitation à un groupe » (D-116). Complétée par D-117 (affichage des notifications imposées). Modifiée par D-142 (plus de notification de fin d'import ni d'export).
