#!/usr/bin/env bash
# Checks a file of variables, then records them in Vercel, for production only (docs/deployment.md,
# step 4). It names the variables and never prints a value. Written for bash 3.2, the one of macOS.
#   ./tools/vercel-env.sh [--check] [--replace] [file]
#   --check: only read the file, without calling Vercel. --replace: change those already there.
#   VERCEL_BIN: another Vercel command, to try the script with a fake one.

# Inherited, these would print the values (x) or give them to every command (a).
set +ax
set -euo pipefail
LC_ALL=C # one byte, one character: lengths and ranges are the same on every machine

CONFIG="PUBLIC_URL DATABASE_URL CLIENT_IP_HEADER"
SECRETS="DATABASE_AUTH_TOKEN SESSION_SECRET CRON_SECRET INSTALL_CODE"

stop() {
  echo "$1 Nothing was sent." >&2
  exit 1
}

problems=0
problem() {
  echo "- $1" >&2
  problems=$((problems + 1))
}

trim() { # the result is in REPLY
  REPLY="${1#"${1%%[![:space:]]*}"}"
  REPLY="${REPLY%"${REPLY##*[![:space:]]}"}"
}

# Never `source`: a file of variables must not run. Each value goes in given_<NAME>.
# A line that is not understood is told by its number: it could be a piece of a secret.
read_file() {
  local number=0 seen=" " others="" line name value
  local known="^(${CONFIG// /|}|${SECRETS// /|})$" unsafe="*[^!-~]*"
  while IFS= read -r line || [ -n "$line" ]; do
    number=$((number + 1))
    trim "$line" && line="$REPLY"
    case "$line" in
      '' | '#'*) continue ;;
      *=*) ;;
      *) problem "Line $number: not in the NAME=value form."; continue ;;
    esac
    trim "${line%%=*}" && name="$REPLY"
    trim "${line#*=}" && value="$REPLY"
    if ! [[ "$name" =~ $known ]]; then
      problem "Line $number: this name is not one to record."
      others=yes
      continue
    fi
    [[ "$seen" != *" $name "* ]] || problem "$name: given twice."
    seen="$seen$name "
    case "$value" in
      \"*\" | \'*\') value="${value:1:${#value}-2}" ;;
      \"* | \'*) problem "$name: the value must end at its closing quote." ;;
    esac
    # A comment after the value shows here too. The apostrophe is the quote used to send.
    if [[ "$value" == $unsafe || "$value" == *\'* ]]; then
      problem "$name: no space, accent, apostrophe or comment in a value."
    fi
    printf -v "given_$name" '%s' "$value"
  done < "$file"
  [ -z "$others" ] || echo "  Only these are: $CONFIG $SECRETS. A development .env does not go" \
    "to production: APP_ENV and AUTH_MODE must keep their default there, ports are not used." >&2
}

# The checks of api/src/learning_app_api/config.py in production, before the deployment fails.
check_values() {
  local name value host
  local site='^https://([A-Za-z0-9.-]+)(:[0-9]{1,5})?(/.*)?$'
  local database='^libsql://[A-Za-z0-9.-]+(:[0-9]{1,5})?/?$' # nothing after: a token would be readable
  for name in $CONFIG DATABASE_AUTH_TOKEN; do
    value="given_$name"
    [ -n "${!value}" ] || problem "$name: missing."
  done
  if [[ "$given_PUBLIC_URL" =~ $site ]]; then
    host="$(printf '%s' "${BASH_REMATCH[1]}" | tr '[:upper:]' '[:lower:]')"
    case "$host" in
      localhost | 127.0.0.1 | *.localhost | *.test) problem "PUBLIC_URL: must not be this machine." ;;
    esac
  elif [ -n "$given_PUBLIC_URL" ]; then
    problem "PUBLIC_URL: must be the address of the site, in https://."
  fi
  if [ -n "$given_DATABASE_URL" ] && ! [[ "$given_DATABASE_URL" =~ $database ]]; then
    problem "DATABASE_URL: must be the address given by Turso, in libsql://, and nothing after it."
  fi
  for name in SESSION_SECRET CRON_SECRET INSTALL_CODE; do
    value="given_$name"
    value="${!value}"
    if [ -n "$value" ] && [[ ${#value} -lt 32 || "$value" == local-only* ]]; then
      problem "$name: must be a private value of at least 32 characters."
    fi
  done
  if [ -n "$given_SESSION_SECRET" ] && [ "$given_SESSION_SECRET" = "$given_CRON_SECRET" ]; then
    problem "CRON_SECRET: must differ from SESSION_SECRET."
  fi
  if [ -n "$given_INSTALL_CODE" ]; then
    case "$given_INSTALL_CODE" in
      "$given_SESSION_SECRET" | "$given_CRON_SECRET")
        problem "INSTALL_CODE: must differ from SESSION_SECRET and CRON_SECRET." ;;
    esac
    [ ${#given_INSTALL_CODE} -le 200 ] || problem "INSTALL_CODE: 200 characters at most."
  fi
}

# Prints the names in production. The list holds readable values, and an error would quote them:
# it fails without a word.
READ_NAMES='
try {
  const { envs } = JSON.parse(require("fs").readFileSync(0, "utf8"));
  console.log(envs.map(({ key, target }) => {
    if (typeof key !== "string" || ![target].flat().includes("production")) throw 0;
    return key;
  }).join(" "));
} catch { process.exit(1); }'

in_vercel() { [[ "$present" == *" $1 "* ]]; }

# One request for all the variables of a type. The values go through standard input: the arguments
# of a command show in the list of processes.
send() {
  local type="$1" name value lines="" sent="" force="" output
  shift
  for name in "$@"; do
    value="given_$name"
    value="${!value}"
    if in_vercel "$name"; then
      if [ -z "$value" ] || [ -z "$replace" ]; then
        echo "$name: already in Vercel, kept.${value:+ --replace changes it.}"
        continue
      fi
      force=--force
    fi
    [ -n "$value" ] || continue
    lines="$lines$name='$value'"$'\n'
    sent="$sent $name"
  done
  [ -n "$sent" ] || return 0
  if ! output="$(printf '%s' "$lines" |
    "$cli" env set --file - --environment production --type "$type" $force 2>&1)"; then
    for name in $CONFIG $SECRETS; do
      value="given_$name"
      value="${!value}"
      [ -z "$value" ] || output=${output//"$value"/***}
    done
    printf '%s\n' "$output" >&2
    echo "Vercel did not record all of these:$sent. Nothing was sent after them." >&2
    exit 1
  fi
  echo "Recorded in Vercel, production, $type:$sent."
}

check="" replace="" file=""
for argument in "$@"; do
  case "$argument" in
    --check) check=yes ;;
    --replace) replace=yes ;;
    -*) stop "Usage: $0 [--check] [--replace] [file]." ;;
    *) [ -z "$file" ] || stop "Only one file."; file="$argument" ;;
  esac
done
root="$(cd "$(dirname "$0")/.." > /dev/null && pwd)"
file="${file:-$root/.env.vercel}"
if [ ! -r "$file" ] || [ -d "$file" ]; then
  stop "$file cannot be read. Copy .env.vercel.example to .env.vercel, then fill it."
fi

for name in $CONFIG $SECRETS; do
  unset "given_$name" # one that is exported would stay so
  printf -v "given_$name" '%s' ""
done
read_file
check_values
[ "$problems" -eq 0 ] || stop "To correct in $file: $problems."
[ -n "$given_INSTALL_CODE" ] || echo "INSTALL_CODE: empty, not sent." \
  "Unless Vercel already has one, nobody can become an administrator."
if [ -n "$check" ]; then
  for name in SESSION_SECRET CRON_SECRET; do
    value="given_$name"
    [ -n "${!value}" ] || echo "$name: empty. It will be created, unless Vercel already has one."
  done
  echo "$file: correct. Vercel was not called."
  exit 0
fi

cd "$root"
[ -f .vercel/project.json ] || stop "No linked Vercel project here: run \`vercel link\` (step 3)."
cli="${VERCEL_BIN:-$root/tools/node_modules/.bin/vercel}"
[ -n "${VERCEL_BIN:-}" ] || [ -x "$cli" ] || cli=vercel
command -v "$cli" > /dev/null || stop "Vercel command not found: run \`make deploy-tools\`."

# Without this list, an existing SESSION_SECRET could be replaced by a new one.
present="$("$cli" env list --environment production --json | node -e "$READ_NAMES")" ||
  stop "The list of the variables already in Vercel cannot be read."
present=" $present "

for name in SESSION_SECRET CRON_SECRET; do
  value="given_$name"
  if [ -z "${!value}" ] && ! in_vercel "$name"; then
    printf -v "$value" '%s' "$(openssl rand -hex 32)"
    value="${!value}"
    [ ${#value} -eq 64 ] || stop "$name: openssl could not create it."
    echo "$name: empty, created."
  fi
done
if [ -n "$replace" ] && [ -n "$given_SESSION_SECRET" ] && in_vercel SESSION_SECRET; then
  echo "Replacing SESSION_SECRET makes every recovery code unreadable (D-165): whoever also forgot" \
    "their password loses their account."
  printf 'Type SESSION_SECRET to replace it: '
  read -r answer || true
  [ "$answer" = SESSION_SECRET ] || stop "Not confirmed."
fi

send secret $SECRETS
send config $CONFIG
echo "Vercel reads them at the next deployment."
