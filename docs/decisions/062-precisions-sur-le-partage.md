# ADR 062 — Précisions sur le partage

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-62
- Completed or changed by: ADR 063, 064, 163

## Decision
Précisions sur le partage (complète D-42, D-53 et D-54) : partager avec une adresse sans compte crée un droit en attente, qui s'active à la première connexion avec cette adresse. L'app affiche le même message que le compte existe ou non, et n'envoie pas d'e-mail en première version. La personne qui reçoit un partage est prévenue dans l'app (type réglable, D-54). Le choix du droit explique chaque niveau en une ligne et grise ceux au-dessus du sien. Au retrait d'un droit, l'app dit si la personne garde un accès hérité d'un deck ou d'un label. Complétée par D-63 (partage par pseudonyme) et D-64 (invitations en attente).
