# ADR 080 — Suppression de compte en deux temps, annulable

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-80
- Completed or changed by: ADR 157

## Decision
Suppression de compte en deux temps (complète D-38 et D-67) : **délai d'annulation**, fixé par la configuration. Le compte est désactivé tout de suite ; se reconnecter pendant ce délai permet d'annuler, sans rien perdre. Les autres voient toujours le pseudonyme, barré, avec la mention « suppression en cours ». Rien n'est effacé ni transmis ; les objets gardent leurs droits. **Succession**, à la fin du délai : la progression et les données personnelles sont effacées, et la succession démarre. Les autres voient « compte supprimé » à la place du pseudonyme, avec la mention « succession en cours » sur chaque objet en attente d'un nouveau créateur. Le texte barré est toujours accompagné de sa mention, pour ne pas reposer sur la seule apparence.
