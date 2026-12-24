# ADR 118 — Historique des notifications

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-118

## Decision
Historique des notifications (complète D-54, D-79 et D-99) : la cloche montre les notifications non lues, avec un lien « Voir l'historique ». L'historique garde toutes les notifications reçues, lues ou non, de la plus récente à la plus ancienne, rangées par jour, avec un filtre par type et « Non lues ». Ouvrir une notification mène à l'objet concerné, si l'on y a encore accès ; sinon son texte reste lisible. « Tout marquer comme lu » les garde dans l'historique. Une notification d'un type désactivé n'y entre pas. Durée de conservation fixée par la configuration, valeur par défaut dans le TAD ; l'historique est effacé avec le compte.
