# ADR 145 — Retour en arrière d'une version et d'une migration

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-145

## Decision
Retour en arrière (précise le TAD, section 8). Une migration passe en entier ou ne laisse rien. Elle reste compatible avec la version de l'app juste avant : remettre cette version suffit, la base reste telle quelle et rien n'est perdu. Défaire une migration déjà en service efface ce qui a été saisi depuis dans ce qu'elle a ajouté : c'est une commande (`make rollback`), lancée par une personne, jamais automatique. Remettre seul la version précédente quand la nouvelle ne répond pas : à étudier en phase 8, avec Vercel.
