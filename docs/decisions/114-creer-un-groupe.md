# ADR 114 — Créer un groupe : la liste d'abord

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-114
- Completed or changed by: ADR 116

## Decision
Créer un groupe : la liste d'abord (modifie D-88 et D-95) : à la création, l'app demande le nom du groupe et la liste des membres, qu'on peut laisser vide. Le lien ou le code d'invitation ne se crée pas à ce moment ; on le demande ensuite, depuis la page du groupe, si on en a besoin. Modifiée par D-116 : la personne invitée doit accepter.
