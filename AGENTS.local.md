# Learning App — settings and conventions

**This file is yours. `install.sh` never overwrites it, and `/ztp-setup` is its only creator.**
`AGENTS.md` belongs to the method and is rebuilt on every update — write nothing there.

Every value below is read by the pipeline commands. One setting per line, `Name: value`, nothing
else on the line: a command reads the value as everything after the colon, trimmed. Change any of
them at any time.

**After changing anything here, rerun `install.sh`** — it reassembles `AGENTS.md` from the method's
rules plus this file, and `AGENTS.md` is what an agent loads automatically. Settings are also read
straight from here, so those take effect immediately; the conventions at the bottom only reach an
agent through `AGENTS.md`, and stay stale until you reinstall.

## Pipeline settings

```
Merge mode:        pr
Target branch:     dev
Plan validation:   human
Ship confirmation: human
Story track:       auto
Flow threshold:    2
Design source:     internal
Design skill:      —
Design tool:       —
Design validation: human
Test budget:       25
Test validation:   agent
Fix level:         critical
Critical fix loops: 2
Major fix loops:   1
Verification mode: record
Full suite:        execute-end
E2E stage:         ship
E2E scope:         story
E2E smoke:         —
E2E targets:       —
Build stage:       ship-if-route
Issue tracker:     github
Worktree root:     .worktrees/
Sandbox port base: 3000
Sandbox vars:      API_PORT, WEB_PORT, PUBLIC_URL, DATABASE_URL
Sandbox schema:    api/src/learning_app_api/store/migrations/
Sandbox reset:     —
Intent source:     repo
Intent read:       —
Intent write:      —
Ops days:          7
Ops window:        —
Ops rollback threshold: —
Protected paths:   []
Production commands: []
Merge commands:    []
Merge resolve:     —
Eval model:        —
Eval config paths: []
Eval timeout:      600
CI review:         no
CI evals:          no
```

| Setting | Accepted values |
| --- | --- |
| Merge mode | `local` (squash-merged locally, no review platform) · `pr` (a pull request against the target branch) |
| Plan validation | `human` (a checkpoint blocks until you validate) · `autonomous` (the agent validates its own plan) |
| Ship confirmation | `human` (asked before any merge) · `automatic` |
| Design source | `internal` (the agent draws, using `Design skill`) · `external` (a brief goes to `Design tool`). Still `—` on a product with a user interface → `/ztp-design-system` sets it from the tool chosen there |
| Design validation | who approves a story's design before it is planned: `human` (a checkpoint blocks until you validate) · `agent` (the agent checks it against the story's criteria and the design system, and validates it itself) |
| Story track | `auto` (the story's complexity picks the lane) · `full` (always the six-phase pipeline) · `flow` (always `/ztp-flow`) |
| Flow threshold | complexity at or below which `auto` picks `/ztp-flow` |
| Test budget | tests per story, the only budget — a plan cannot raise it; a story that needs more stops |
| Test validation | who reviews the acceptance tests before any code: `agent` (the reviewer, fresh context) · `human` (a checkpoint blocks) |
| Fix level | `critical` (only blocking reviews trigger correction) · `major` (also correct majors); absent → `critical` |
| Critical fix loops | non-negative integer, maximum correction/review attempts triggered by a critical or blocked review per story; absent → `2`. `0` stops at the first blocking review |
| Major fix loops | non-negative integer, maximum correction/review attempts triggered by majors per story with `Fix level: major`; absent → `1`. `0` leaves majors in the report and proceeds to Ship |
| Verification mode | `record` (the implementer records what it ran; the reviewer checks the record instead of re-running) · `rerun` (the reviewer runs everything itself) |
| Full suite | when the whole unit suite runs: `execute-end` · `ship` · `both` |
| E2E stage | when the end-to-end suite runs: `execute-end` · `ship` · `ci` · `—` |
| E2E scope | what the ship's single run covers: `story` (the spec files the story's diff adds or changes, plus `E2E smoke`; an older `nominal` reads as `story`) · `full` (the whole suite — normally CI's job) |
| E2E smoke | the few spec files every ship also runs, comma-separated — sign-in and the core loop, nothing more. `—` means none |
| E2E targets | where the end-to-end suite runs during the story cycle — browsers (e.g. `chromium`), devices or simulators, platforms; `—` means the project's own default. Ship always runs them all |
| Sandbox port base | a story's port or instance number is this plus its story number (`s04` → 3004) — see the `story-sandbox` skill. `—` when the product listens on nothing |
| Sandbox vars | the configuration values that must point at the story's own resources (a web app's own URLs, a mobile app's API base URL…), comma-separated |
| Sandbox schema | paths whose change means a schema or storage-format change, so the story gets its own data, comma-separated |
| Sandbox reset | the command that resets and seeds the local data |
| Build stage | when the release build runs: `ship-if-route` (only when a route, a manifest or the packaging configuration moved) · `ship` · `review` · `ci` · `—`. In a compiled language the test command already compiles; this setting governs the release build (optimized binary, package, bundle) |
| Intent source | `repo` (`docs/intents/`) or `tracker` (canonical external record, local pointer); applies only to new changes on an existing product |
| Intent read / Intent write | exact commands for the chosen tracker; environment: `ZTP_INTENT_REF`, `ZTP_INTENT_FILE`. `—` disables that access |
| Ops days | positive number of days for a periodic report; a caller may supply N explicitly |
| Ops window | positive number of minutes after deployment to observe; `—` means undecided |
| Ops rollback threshold | explicit metric, comparator, value, unit and window; `—` means the rollback assessment is unavailable |
| Protected paths | JSON array of repo-relative glob patterns; a trailing `/` protects its subtree. `[]` explicitly protects none |
| Production commands | JSON array of regular expressions for commands that must be blocked under Claude Code; `[]` declares none |
| Merge commands | JSON array of regular expressions for merge commands. Capture the target as `(?P<branch>...)` or declare `Merge resolve`; an unresolved target blocks |
| Merge resolve | exact read-only command returning the target `feature/<id>` or `chore/<id>`; receives `ZTP_GUARD_COMMAND`. `—` requires a branch capture |
| Eval model | exact model chosen by the declared headless runner; `—` disables evals |
| Eval config paths | JSON array of existing repo-relative current rules/skills/hooks to overlay on each pinned task base; must be nonempty to run |
| Eval timeout | positive maximum seconds for each headless/check command |
| CI review / CI evals | `yes` or `no`; optional jobs disabled by default |

## Project profile

Settled once by `/ztp-architect`, read by every agent. What is written here is never asked
again, and a tool it does not name is never proposed — no browser test on a product that has
no browser.

```
Product type:       web app
Target environment: browser
UI check:           browser via playwright
E2E tool:           playwright
```

| Setting | What it says |
| --- | --- |
| Product type | from the PRD: `web app` · `mobile app` · `desktop app` · `api` · `cli` · `library` · `internal tool` · `system` · … |
| Target environment | where the product runs and is checked: `browser` · `ios simulator` · `android emulator` · `desktop` · `terminal` · `server` · `device` · … |
| UI check | how a screen is opened and looked at, e.g. `browser via <tool>`, `ios simulator + screenshot`. `—`: the product has no user interface — no screen is opened, no mockup is drawn |
| E2E tool | the end-to-end tool the `E2E` command runs, e.g. `playwright`, `detox`, `maestro`, `ctest`, `pytest`. `—`: none |

## Project commands

```
Package manager:   uv (api), pnpm (web, e2e)
Test:              make check
Test focused:      uv run --project api pytest -c api/pyproject.toml {files}
Typecheck:         pnpm --dir web typecheck
E2E:               make test-e2e
Build:             pnpm --dir web build
Deploy:            —
Smoke test:        —
Rollback:          —
Deployment logs:   —
Error tracking:    —
Performance signals: —
Usage signals:     —
Secret scan:       —
Review history:    —
Eval runner:       —
Eval check:        —
CI review runner:  —
```

A command left at `—` is one the agents cannot run: they say so rather than guess one.
`Test focused` runs only the given test files: `{files}` is replaced by their paths
(e.g. `pnpm vitest run {files}`). Left at `—`, the agents run `Test` followed by the paths.
`Deploy`, `Smoke test` and `Rollback` are filled by `/ztp-architect` when they are commands; a
manual step stays `—` here and is described in `docs/deployment.md`.

Observability is optional: `/ztp-setup` offers deployment logs and error tracking without
requiring them. `/ztp-ops` supplies its UTC windows/release as `ZTP_OPS_*` environment values
(see the command); the declared wrappers must support them or return filterable evidence.
With `--hooks`, `Secret scan` is required to commit: it must scan the exported staged blobs
at `ZTP_SCAN_DIR` and exit nonzero on a secret or an error. The hook runs it from the repo
root and never prints scanner output. `—` blocks commits rather than skipping the scan.
Guard arrays are declarations, not guessed defaults; review them before enabling hooks.

Headless contracts and CI activation are documented in DOC.md. `Eval runner` receives
`ZTP_EVAL_TASK`, `ZTP_EVAL_RESULT`, `ZTP_EVAL_MODEL`; `Eval check` also receives
`ZTP_EVAL_WORKTREE` and `ZTP_EVAL_ACCEPTED`. Both run with the replay as cwd. The checker
command/script must be trusted and outside the replay; use `ZTP_EVAL_SOURCE` to locate it.

## Project conventions

### zero-to-prod, et ce que le projet impose

Les documents d'avant sont dans `assets/archives/` : on peut les lire, on ne les modifie pas.

Quand la méthode contredit une règle ci-dessous, le projet l'emporte :

- Commit, push et PR seulement sur demande. Jamais de commit direct sur `dev` ni `main`, même pour un document de cadrage, une intention ou un réglage : une branche `chore/<id>` et une PR.
- La fusion est faite par une personne, sur GitHub. Le format des commits est celui de `CONTRIBUTING.md`.
- Ne jamais lire `.env` ou `.env.*` (sauf `*.example`), ni les copier soi-même dans un worktree. Seul Claude Code y copie `.env` et `.env.local`, par `.worktreeinclude`, dans les worktrees qu'il crée. S'il en faut un ailleurs, le demander à la personne.
- `dev` n'est pas en ligne : `/ztp-ship` s'arrête après la fusion dans `dev`. La production vient d'une PR de `dev` vers `main` (`docs/deployment.md`).
- Toutes les décisions sont dans `docs/decisions/`, un fichier par décision : D-58 est le fichier `058-…`. Le statut `accepted` fait loi. La ligne « Completed or changed by » donne les décisions plus récentes à lire avec elle : elles l'emportent. `proposed` se respecte de la même façon, mais attend l'accord de la personne : ne pas passer une décision à `accepted` sans lui demander.
- Les stories s01 à s29 sont livrées dans `dev`, sans recherche, plan ni revue à leur nom : voir « Lire l'état des stories » dans `docs/stories.md`. `/ztp-status` les compte comme fusionnées et ne propose aucune commande pour elles. Une dépendance fusionnée dans `dev` suffit pour commencer une story.

### Consignes du projet

Consignes pour les agents IA qui travaillent dans ce dépôt (Claude Code, Codex, Cursor, Copilot, …). Le process de contribution (branches, commits, PR, décisions, tests) est dans [CONTRIBUTING.md](CONTRIBUTING.md) et s'applique aussi aux agents.

Lis `docs/prd.md` avant tout travail.

### Règles pour les agents

- Ne commite et ne pousse que sur demande. Ne fusionne jamais : la fusion se fait sur GitHub, par un humain.
- Vérifie la branche avant de commiter ; ne change pas de branche sous du travail non commité.
- Ne lis, n'affiche et ne copie jamais `.env` ni `.env.*` (sauf `*.example`).
- Ne sors pas du périmètre demandé : une idée hors périmètre se signale, elle ne se code pas.

### Projet

App de flash cards multi-utilisateur : decks de cartes, révision par répétition espacée, partage de decks et de cartes avec des utilisateurs ou des labels d'utilisateurs (pas de groupes), decks publics, usage anonyme sans fichier, rôle de créateur, délégation de droits, labels servant de dossiers et de groupes (modèle ReBAC), modération, export des données, import de fichiers (CSV/TSV, Markdown), import et export de decks Anki (`.apkg`). **Sans IA**.

`docs/prd.md` est la référence produit : périmètre, règles, contraintes, hors-périmètre et critères d'acceptation (CA-xx). Lis-le avant toute fonctionnalité. `docs/stories.md` dit ce qui est livré et ce qui reste à faire.

### Commandes

Stack complète (Docker d'abord, même commande en local et en CI) :

```bash
make up              # construit et démarre, avec la version tirée de git
make check           # avant chaque commit : style, sécurité du code, types, tests, build (-j2 : plus rapide)
make test-turso      # tests de l'API sur le serveur de Turso : si le changement touche la base
make test-stack      # démarre une stack jetable (ports 18000 et 13000), la teste, la supprime
make test-e2e        # même stack, mêmes ports, dans un vrai navigateur : si le changement touche un écran
make security        # secrets, dépendances, Dockerfiles et images (Trivy)
```

API (`api/`, Python 3.14, gérée par `uv`) :

```bash
cd api
uv sync
```

```bash
make dev-api                      # API sans Docker, avec rechargement ; documentation sur /api/docs
make contract                     # après un changement de routes : contrat et types du site
make migration NAME="add decks"   # nouvelle migration, à relire
```

Web (`web/`, Node 26, `pnpm@12.29.0`) :

```bash
cd web
pnpm install
pnpm dev       # dev server
pnpm build
pnpm lint      # eslint (next core-web-vitals + typescript)
```

Tests : `pytest` (`api/tests/`, et `tests/stack/` sur la stack Docker), `node --test` (`web/**/*.test.ts`), Playwright et axe (`e2e/`, sur la stack Docker, étiquetés `@CA-xx`). Style Python : `ruff`, configuré dans `ruff.toml`, règles de sécurité comprises.

### Architecture cible

Le détail est dans `docs/architecture.md` : services, dossiers et ce que chacun peut importer, données, droits, sécurité, valeurs par défaut. Lis la section utile avant de coder.

- **Contrat d'API d'abord** : le back-end FastAPI expose un contrat OpenAPI ; le client Next.js ne parle qu'à ce contrat, jamais directement à la base ni au stockage.
- **Règles métier en code pur** : planification des révisions, calcul des droits effectifs et lecture des fichiers importés (CSV, Markdown, Anki) ne connaissent pas le stockage et ont des tests unitaires. Garde-les hors des routes FastAPI et de la couche de persistance.
- **Stockage** : tout va en base : SQLite, un fichier en local et Turso sur Vercel (D-141). Rien ne tourne en arrière-plan (D-142). Pas de stockage d'objets en première version : un fichier importé est lu puis supprimé (D-125). Les images et les sons arriveront avec l'API S3 (D-27).
- **Config** : uniquement par variables d'environnement, avec des valeurs par défaut dans `docker-compose.yml` (`${VAR:-default}`) et documentées dans `.env.example`.
- **Client** : web responsive, installable en PWA ; pas d'app native (D-34).
- **Auth** : un mot de passe, seul mode accepté en prod (D-159), pour tout ce qui dépasse l'usage anonyme (activable, ses propres decks seulement, base seule, fichier importé supprimé après import, D-45). Une adresse tapée n'est pas vérifiée : elle n'ouvre aucun accès (D-163). Google viendra s'y ajouter ; un mock Google doit permettre de tester hors ligne (local et CI). Le mock comme l'authentification doivent pouvoir s'activer et se désactiver.
- **Isolation** : un deck est privé par défaut ; on n'y accède que par un droit (direct, via un label que l'on porte, via un label que porte l'objet, ou lecture si public, pour les utilisateurs connectés, D-46), ou par un lien de lecture sans compte, limité et révocable (D-97).

Règles métier qui ne s'inventent pas (voir `docs/prd.md` et les décisions D-xx pour le détail) :
- La progression est propre à chaque utilisateur et à chaque carte à réviser ; remettre à zéro ne vaut que pour soi ; suspendre vaut pour soi, ou pour tous ceux qui ont accès au deck avec le droit de gestion (D-59) ; un intervalle global (jours) et un intervalle quotidien (dans la journée, qui commence à 2 h UTC, D-136) ; quatre modes (Révision du jour, Apprendre, Examen, Bachoter), où seule la première note du jour d'une carte nouvelle ou à échéance fait avancer l'intervalle global (D-58) ; pas de limite de cartes par jour ; un deck public ou partagé n'entre dans mes révisions que si je l'ajoute (D-50), ou si je suis le dossier qui le contient (D-94). Une note donnée sans réseau est renvoyée et ne compte qu'une fois (D-101).
- Droits : lecture < édition < gestion < propriétaire < créateur. On ne délègue jamais plus que son propre droit. Deck, carte et label ont exactement un créateur, une personne, qu'on ne retire pas et qui ne part qu'en transmettant le rôle à un autre utilisateur ; seul lui supprime l'objet (D-21). Le destinataire d'une transmission doit accepter dans un délai réglable (un mois par défaut) ; sinon l'app indique au créateur la personne suivante dans l'ordre de succession et, sans réponse de sa part, lui propose le rôle ; le créateur garde son rôle tant que personne n'a accepté (D-38, D-67). À la suppression d'un compte, la succession ne commence qu'après un délai d'annulation (D-80). Un dossier transmet au plus l'édition à son contenu, même à qui le gère (D-70). On ne partage avec un groupe que si on en est propriétaire ou modérateur (D-68). Personne n'entre dans un groupe sans son accord : invitation à accepter, ou lien ouvert par la personne (D-116).
- Un utilisateur n'est montré aux autres que par son pseudonyme : jamais son nom ni son e-mail, ni à l'écran ni dans une réponse de l'API (D-60). Deux exceptions : l'auteur d'une invitation voit l'adresse qu'il a saisie (D-64) ; les propriétaires et modérateurs d'un groupe voient le nom d'un membre s'il l'a choisi, groupe par groupe (D-66, D-96). Suivi de classe : seulement les propriétaires qui ont déclaré enseigner au groupe ; progression partagée par défaut, que l'élève informé peut arrêter ; jamais les notes, ni un deck hors du groupe, API comprise (D-108, D-115) ; l'évolution semaine par semaine, depuis l'entrée dans le groupe (D-139). Pseudonyme unique et modifiable, e-mail obligatoire, nom et prénom facultatifs (D-63). Créer un compte demande de déclarer l'âge minimum (15 ans par défaut, paramétrable), sans date de naissance (D-89), et l'écran cite l'article de loi (D-90).
- « Label » est le terme du modèle. À l'écran, toujours Étiquette (personnel), Dossier (partagé) ou Groupe (personnes), jamais « label » (D-69). Une « étiquette publique » (catalogue) n'est pas un label : saisie libre, visible de tous, aucun droit (D-110, D-111).
- Label sur des decks et des cartes : personnel par défaut (tri, invisible des autres, simple lecture de l'objet suffit) ; une fois partagé, c'est un dossier qui donne accès à ce qu'il contient, et y ranger un objet demande la gestion de l'objet et l'édition du label. Partage refusé s'il contient un objet que l'on ne gère pas. Label sur des utilisateurs : jamais personnel, c'est un groupe ; la modération gère ses membres sans droit sur les objets (D-39).
- Modèle ReBAC : droit effectif = le plus haut des droits obtenus par un chemin de relations (utilisateur ou label porté → deck, carte ou label ; deck → ses cartes ; label → objets qui le portent), et de la lecture publique. Pas de règle d'accès, pas de plafond (D-39).
- Signalement d'un deck public : son auteur le suit et le commente ; le créateur du deck ne doit jamais pouvoir l'identifier, ni lire son texte, API comprise (D-73).
- Interface en français et en anglais : aucun texte d'interface en dur, l'API renvoie des codes que le client traduit (D-86). Langue par défaut : celle du navigateur, jamais de localisation par l'adresse IP (D-87). Les nouveaux textes ne sont plus tenus d'être neutres (D-149, remplace D-82). Chaque erreur affichée montre son code (D-150) : on passe par `useErrorText`.
- En production, l'app refuse de démarrer sans authentification ou avec le mock Google (D-85), et pour l'instant aussi avec Google (D-159).
- Algorithme de révision : FSRS (D-12). Modifier le contenu d'une carte : « correction mineure » garde la progression de chacun, « changement de sens », choisi par défaut, la remet à zéro pour tous (D-51, D-104).
- Partager donne accès à l'original ; copier crée un objet indépendant.
- Première version en texte seul : ni image ni son pour l'instant (D-49, P-3).
- Un import se termine toujours par un rapport (créé, refusé, non repris, avec la raison). Il va dans un nouveau deck ou dans un deck existant (droit d'édition), et ne modifie jamais les cartes déjà là ni une progression (D-74).

### Web : Next.js 16

Avant de toucher `web/`, lis [web/AGENTS.md](web/AGENTS.md) : il est régénéré par `next dev` et signale que cette version de Next.js diffère de ce que les modèles connaissent.

Apparence (D-48) : trois styles (Fiche, Cahier, Jeu) en clair et en sombre, définis par les tokens `--ui-*` de `web/app/themes.css` et exposés en utilitaires Tailwind dans `web/app/globals.css` (`bg-surface`, `text-muted`, `rounded-card`, `font-head`…) et en classes `.btn`, `.field`, `.card`, `.badge`, `.paper`. Couleurs, polices et rayons passent uniquement par ces tokens, jamais en dur. Une nouvelle couleur se définit dans les six blocs de `themes.css`, une forme dans les trois blocs de style ; `themes.test.ts` vérifie les contrastes et les oublis. Les composants sont dans `web/components/ui` (bouton, champ, carte, badge, icône) ; `pnpm dev` puis `/design` les montre dans les six thèmes. Le mode sombre se cible avec `dark:`, qui suit `data-theme` sur `<html>`.

Textes d'interface dans `web/messages/` (une clé par texte, dans chaque langue). Chaque page est calculée à la demande, à cause de la CSP à nonce de `web/proxy.ts` (D-132). Tailwind 4 passe par le loader Turbopack `@tailwindcss/turbopack`. Consulte `web/node_modules/next/dist/docs/` avant d'écrire du code Next.js.

### Zone rules

| Zone | Paths | Rule | Summary |
|---|---|---|---|
| api-domain | `**/api/src/learning_app_api/domain/**`, `**/api/tests/domain/**` | .claude/rules/api-domain.md | API, couche `domain` : les règles métier |
| api-routes | `**/api/src/learning_app_api/routes/**`, `**/api/src/learning_app_api/auth/**`, `**/api/src/learning_app_api/deadlines/**`, `**/api/tests/routes/**`, `**/api/tests/deadlines/**` | .claude/rules/api-routes.md | API, couches `routes`, `auth` et `deadlines` : l'entrée |
| api-services | `**/api/src/learning_app_api/services/**`, `**/api/tests/services/**` | .claude/rules/api-services.md | API, couche `services` : les cas d'usage |
| api-store | `**/api/src/learning_app_api/store/**`, `**/api/tests/store/**` | .claude/rules/api-store.md | API, couche `store` : l'accès aux données |
| api | `**/api/src/**`, `**/api/tests/**`, `**/api/pyproject.toml` | .claude/rules/api.md | API : règles communes |
| database | `**/api/src/learning_app_api/store/tables.py`, `**/api/src/learning_app_api/store/migrate.py`, `**/api/src/learning_app_api/store/cascade.py`, `**/api/src/learning_app_api/store/migrations/**`, `**/api/tests/store/test_migrate.py` | .claude/rules/database.md | Base de données : tables et migrations |
| web | `**/web/**` | .claude/rules/web.md | Site |
