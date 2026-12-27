#!/bin/bash
# PostToolUse sur Edit|Write : lance le lint du projet sur le fichier que l'agent vient de modifier.
# Rien n'est installé : sans les dépendances du dossier, le script se tait.
fichier=$(jq -r '.tool_input.file_path // empty')
[ -f "$fichier" ] || exit 0

# Le dossier vient du fichier, pas de CLAUDE_PROJECT_DIR : il est souvent dans un worktree.
depot() { git -C "$1" rev-parse --path-format=absolute --git-common-dir 2>/dev/null; }
dossier=$(cd "$(dirname "$fichier")" && pwd -P) || exit 0
[ "$(depot "$dossier")" = "$(depot "$(dirname "$0")")" ] || exit 0
racine=$(git -C "$dossier" rev-parse --show-toplevel 2>/dev/null) || exit 0
chemin="$dossier/$(basename "$fichier")"

case "${chemin#"$racine"/}" in
  web/*.ts|web/*.tsx|web/*.js|web/*.jsx|web/*.mjs)
    command -v node >/dev/null || exit 0
    cd "$racine/web" || exit 0
    lint=("$racine/web/node_modules/.bin/eslint") ;;
  api/*.py|tests/*.py)
    cd "$racine" || exit 0
    lint=("$racine/api/.venv/bin/ruff" check) ;;
  *) exit 0 ;;
esac
[ -x "${lint[0]}" ] || exit 0

if ! sortie=$("${lint[@]}" "$chemin" 2>&1); then
  echo "Lint en échec sur $fichier :" >&2
  echo "$sortie" >&2
  exit 2
fi
exit 0
