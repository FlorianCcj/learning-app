# ADR 073 — Signalements, retrait, contestation et suivi

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-73
- Completed or changed by: ADR 151, 162

## Decision
Signalements, retrait et suivi (complète D-14) : un signalement porte une catégorie (illicite, hors sujet, droit d'auteur, autre) et un texte libre. **Suivi** : la personne qui signale retrouve ses signalements dans « Mes signalements » : ce qu'elle a envoyé, la date, l'état (envoyé, en cours, traité) et la décision. Elle peut y ajouter un commentaire, même après le traitement ; l'administrateur le voit, peut répondre et peut rouvrir le signalement. Elle est prévenue quand l'état change ou qu'on lui répond. Le créateur du deck ne sait jamais qui a signalé et ne voit ni le texte ni les commentaires. **Retrait** : le deck redevient privé tout de suite ; ceux qui l'avaient ajouté perdent l'accès et sont prévenus. Le créateur est prévenu avec le motif, peut contester une fois, et le deck ne peut être republié qu'avec l'accord d'un administrateur. Durée de conservation des signalements fixée dans le TAD (RGPD). Obligations du règlement européen sur les services numériques (DSA) à vérifier avant la mise en production.
