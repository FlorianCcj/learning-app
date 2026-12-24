# ADR 116 — On n'entre dans un groupe qu'avec son accord

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-116
- Completed or changed by: ADR 120, 155, 156, 163

## Context
Question ouverte Q-43 : Une personne ajoutée par une liste (D-88) n'a rien fait pour entrer dans le groupe, et l'app ne vérifie pas qui se déclare enseignant (D-108). Sa progression est-elle partagée tout de suite ?

Recommandation donnée avec la question : Seulement une fois qu'elle a ouvert le groupe et vu l'information. Le partage est alors actif par défaut, comme pour les autres. Jusque-là, sa ligne dit « pas encore venu ». Sinon, n'importe qui pourrait ajouter quelqu'un à un groupe et voir sa progression à son insu.

## Decision
On n'entre dans un groupe qu'avec son accord (modifie D-68, D-88 et D-114, tranche Q-43). **Invitation par pseudonyme, adresse ou liste** : la personne reçoit une invitation et l'accepte ou la refuse. Elle choisit sur la même page que pour un code (D-113) : montrer son nom, et partage de la progression si le groupe a un suivi (D-115). Tant qu'elle n'a pas accepté, elle n'est pas membre : elle ne reçoit aucun droit du groupe et rien n'est montré d'elle. L'invitation est annulable et expire dans le délai de D-64. Les responsables voient « en attente », puis « sans suite » en cas de refus ou d'expiration, sans distinguer les deux, pour ne pas révéler si une adresse a un compte (D-62). **Lien ou code** : ouvrir le lien et demander à entrer vaut accord de la personne ; la validation par les responsables est au choix (D-112). Complétée par D-120 (où retrouver une invitation).
