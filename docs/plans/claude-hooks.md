---
validated: yes
track: chore
---
# Plan — Chore claude-hooks

Branch: `chore/claude-hooks`

## Goal
Deux hooks Claude Code, installés dans le projet et non dans les réglages personnels : lint du fichier que Claude vient de modifier, et son à la fin de chaque tour.

Validé le 2026-12-26 : hook de lint adapté au projet, jusqu'à la PR ; le son « doit être installé en local du projet ».

## Done when
- `.claude/hooks/lint-apres-modif.sh`, exécutable (`100755` dans git), lit `.tool_input.file_path` sur l'entrée standard :

| Fichier modifié | Effet |
|---|---|
| `.ts .tsx .js .jsx .mjs` sous `web/` | ESLint du projet, lancé depuis `web/` |
| `.py` sous `api/` ou `tests/` | `ruff check`, avec le `ruff.toml` du dépôt |
| Tout autre fichier (`e2e/`, qui n'a pas de lint, hors du dépôt, supprimé) | Rien, sortie 0 |

- Lint en échec : sortie 2, avec le fichier et les erreurs sur la sortie d'erreur, que Claude voit. Lint réussi : sortie 0, aucun texte.
- Le dossier vient du fichier modifié (`git rev-parse --show-toplevel`), pas de `CLAUDE_PROJECT_DIR` : une session modifie souvent un worktree de `.worktrees/`.
- Rien n'est installé ni téléchargé : `web/node_modules/.bin/eslint` et `api/.venv/bin/ruff`, appelés directement. Absents, ou `node` introuvable pour ESLint : sortie 0.
- `.claude/settings.json` garde ses règles `permissions` et gagne `hooks` : `PostToolUse` (`Edit|Write`, le script) et `Stop` (`afplay /System/Library/Sounds/Glass.aiff`, tel que fourni).

## Files
- `.claude/hooks/lint-apres-modif.sh` (nouveau, à partir du script fourni)
- `.claude/settings.json`
- `docs/plans/claude-hooks.md`

## Facts checked on 2026-12-26
- Documentation (`https://code.claude.com/docs/en/hooks.md`) : après `PostToolUse`, la sortie 2 montre la sortie d'erreur à Claude, sans annuler la modification. `CLAUDE_PROJECT_DIR` reste le dossier où la session a démarré : bon pour trouver le script, pas le fichier. Forme conseillée : `"command": "${CLAUDE_PROJECT_DIR}/.claude/hooks/…"` avec `"args": []`.
- Temps mesurés sur un fichier : ESLint 1,6 s, ruff 0,04 s.
- **Limites** : le hook ne voit pas un fichier modifié par `Bash` (`sed`, script). Un import ajouté avant son usage est signalé tant que l'usage n'est pas écrit. `afplay` n'existe que sur macOS : ailleurs, le hook `Stop` échoue sans bloquer. Sans `jq`, rien n'est vérifié (sortie 0).
- Le réglage personnel de l'utilisateur a déjà un son de fin : il n'est pas touché. Les deux joueront.

## Escalation check
Code du produit, migration, droits, contrat d'API, règle métier, dépendance : non.

## Verification
- `bash -n`, puis le script essayé avec de vraies entrées JSON : un fichier correct et un fichier fautif par langage, un chemin avec des crochets (`web/app/decks/[id]/…`) et un avec une espace, `e2e/`, un `.md`, un fichier hors du dépôt, un fichier absent, une entrée sans chemin, et un clone sans dépendances. Pour chacun : code de sortie et texte. Les fichiers fautifs sont supprimés ensuite.
- Le même script lancé depuis un autre dossier que le worktree du fichier.
- `python3 -m json.tool .claude/settings.json` ; `permissions` inchangé.
- Pas de `make check` : aucun fichier qu'il contrôle ne change ; la CI le lance sur la PR.
- Non vérifié : les hooks déclenchés par une vraie session, possible une fois `dev` à jour dans le dossier où elle s'ouvre.

## Tasks (ordered)
1. [x] Adapter le script et le rendre exécutable.
2. [x] Compléter `.claude/settings.json`.
3. [x] Lancer la vérification et cocher les tâches.
