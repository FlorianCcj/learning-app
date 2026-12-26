---
validated: yes
track: chore
---
# Plan — Chore claude-permissions

Branch: `chore/claude-permissions`

## Goal
Interdire à Claude Code de lire un fichier `.env`, où qu'il soit, et poser une règle `ask` et une règle `allow`.

Choix validés le 2026-12-26 : `.env` et `.env.local` interdits ; accord demandé avant une fusion de PR ; `make check` permis sans demander.

## Done when
`.claude/settings.json` existe, est suivi par git, et contient exactement ces règles :

| Liste | Règle | Effet |
|---|---|---|
| `deny` | `Read(//**/.env)`, `Read(//**/.env.local)` | Lecture refusée partout sur la machine. Les `*.example` restent lisibles |
| `ask` | `Bash(gh pr merge *)` | Accord demandé avant chaque fusion, même en mode auto |
| `allow` | `Bash(make check)` | Lancé sans demander |

## Files
- `.claude/settings.json` (nouveau)
- `docs/plans/claude-permissions.md`

## Facts checked on 2026-12-26
D'après la documentation de Claude Code (`https://code.claude.com/docs/en/permissions.md`) :
- `//` part de la racine du disque : `Read(//**/.env)` vaut pour tout fichier `.env`. `Read(.env)` ne vaudrait que sous le dossier de travail.
- Ordre : `deny`, puis `ask`, puis `allow`. La première règle qui correspond l'emporte.
- **Limites** : `Read` ne bloque pas un programme (Python, Node) qui ouvre le fichier lui-même. Une règle `Bash` reconnaît la commande écrite normalement, pas une forme détournée. Ce sont des garde-fous, pas une barrière de sécurité.
- `.claude/settings.local.json` est ignoré par git, pas `settings.json`. zero-to-prod n'écrit ce fichier qu'avec `--hooks`, que le projet n'utilise pas.

## Escalation check
Code du produit, migration, droits, contrat d'API, règle métier, dépendance : non.

## Verification
- `python3 -m json.tool .claude/settings.json` sort en 0, et les trois listes sont celles du tableau.
- `git check-ignore .claude/settings.json` ne renvoie rien.
- `git diff --stat origin/dev` ne montre que les deux fichiers.
- Pas de `make check` : aucun fichier qu'il contrôle ne change ; la CI le lance sur la PR.
- Non vérifié : les règles en action, dans une session ouverte sur `dev` à jour. Aucun vrai `.env` n'est ouvert pour l'essayer.

## Tasks (ordered)
1. [x] Créer `.claude/settings.json`.
2. [x] Lancer la vérification et cocher les tâches.
