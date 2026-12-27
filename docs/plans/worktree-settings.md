---
validated: yes
track: chore
---
# Plan — Chore worktree-settings

Branch: `chore/worktree-settings`

## Goal
Régler les worktrees que Claude Code crée lui-même (`claude --worktree`, sous-agents isolés, sessions de l'app), à côté de ceux du parcours, dans `.worktrees/`.

Validé le 2026-12-27 : `.env` et `.env.local` copiés, `baseRef` `fresh`, `bgIsolation` `worktree`, `dev` branche par défaut sur GitHub (déjà fait), jusqu'à la PR.

## Done when
- `.gitignore` : `/.claude/worktrees/`, à côté de `/.worktrees/`, avec un commentaire en anglais comme les autres.
- `.worktreeinclude`, à la racine : `.env` et `.env.local`, rien d'autre. **`.env.vercel` et `.env.turso`, qui portent des secrets de production, n'y sont pas**, et un commentaire le dit. Ancrer les noms à la racine (`/.env`).
- `.claude/settings.json` : `"worktree": { "baseRef": "fresh", "bgIsolation": "worktree" }` ; `permissions` et `hooks` inchangés.
- La règle sur les `.env` dans un worktree, identique dans `AGENTS.local.md` (section « zero-to-prod, et ce que le projet impose ») et dans `AGENTS.md`, devient :

> - Ne jamais lire `.env` ou `.env.*` (sauf `*.example`), ni les copier soi-même dans un worktree. Seul Claude Code y copie `.env` et `.env.local`, par `.worktreeinclude`, dans les worktrees qu'il crée. S'il en faut un ailleurs, le demander à la personne.

## Files
- `.gitignore`, `.worktreeinclude`, `.claude/settings.json`, `AGENTS.local.md`, `AGENTS.md`, `docs/plans/worktree-settings.md`

**Rien d'autre.** Deux autres agents travaillent au même moment, dans `docs/deployment.md` et `api/tests/`. `install.sh` n'est pas lancé : il remettrait d'anciennes versions des agents ; la même ligne est donc écrite à la main dans les deux fichiers.

## Facts checked on 2026-12-27
- Documentation (`https://code.claude.com/docs/en/worktrees.md`, `settings-reference.md`) : `fresh` part de la branche par défaut du dépôt distant ; `bgIsolation: worktree` empêche une session en arrière-plan de modifier le dossier principal ; ce sont les deux valeurs par défaut. `.worktreeinclude` suit la syntaxe de `.gitignore` et ne copie que des fichiers ignorés par git.
- Il ne vaut pas pour les worktrees créés par `git worktree add`, ceux du parcours.
- Aucun `.env` n'existe aujourd'hui dans le projet : rien ne sera copié tant qu'il n'y en a pas.

## Escalation check
Code du produit, migration, droits, contrat d'API, règle métier, dépendance : non.

## Verification
- Dans un dépôt temporaire hors du projet, avec des fichiers `.env*` vides : `git ls-files --others --ignored --exclude-from=.worktreeinclude` ne donne que `.env` et `.env.local`, pas `.env.vercel`, `.env.turso` ni `web/.env`. Le dépôt est supprimé ensuite.
- `git check-ignore .claude/worktrees/x` répond ; `.claude/settings.json` reste suivi.
- `python3 -m json.tool .claude/settings.json` ; `permissions` et `hooks` inchangés.
- La ligne est la même dans `AGENTS.local.md` et `AGENTS.md`.
- Pas de `make check` : aucun fichier qu'il contrôle ne change ; la CI le lance sur la PR.

## Tasks (ordered)
1. [x] `.gitignore` et `.worktreeinclude`.
2. [x] `.claude/settings.json`.
3. [x] La règle, dans les deux fichiers.
4. [x] Vérifier et cocher les tâches.
