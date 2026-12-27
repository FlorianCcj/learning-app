# Deployment — Learning App

> Lu par `/ztp-ship` après chaque fusion. Le résumé d'abord, le guide pas à pas ensuite. Le pourquoi est dans les décisions D-140 à D-145 (`docs/decisions/`), l'architecture dans [architecture.md](architecture.md), sections 1 et 8.

## Environments

| Environment | URL / access point / registry | Deployed from | Configuration and secrets |
|---|---|---|---|
| production | En ligne depuis le 2026-12-27, réservée au compte Vercel du projet (« Vercel Authentication ») : <https://learning-app-ccj.vercel.app>. Projet Vercel (site et API) et base Turso | `main` | Variables de l'environnement « Production » de Vercel, saisies par la personne (guide, étape 4) |

Pas d'environnement d'essai en ligne. En local et en CI, la stack Docker (`make up`, `make test-stack`, `make test-e2e`).

## Deployment trigger

Automatique, à la fusion dans `main` : Vercel construit l'API, met la base à jour, construit le site, puis met en ligne.

**`Target branch` est `dev`, et `dev` n'est pas mise en ligne.** Une story fusionnée dans `dev` n'est donc pas en production. Il faut ensuite une PR de `dev` vers `main`, relue et fusionnée par une personne sur GitHub. `/ztp-ship` s'arrête après la fusion dans `dev` et le dit ; la vérification et le bilan se font après la fusion dans `main`. Aucun agent ne lance `vercel --prod`.

## Smoke test

Le tableau du guide, étape 6 : `/api/health`, page d'accueil, passage quotidien sans jeton, `/api/docs` coupée, région, appel du passage quotidien. Puis le parcours de base : créer un deck, une carte, la réviser. À faire à la main, dans un navigateur connecté à Vercel : le site est réservé pendant les essais, une commande sans compte ne reçoit qu'une redirection. Ce n'est pas encore une commande.

## Rollback

« Instant Rollback » dans Vercel (guide, étape 7) : le site et l'API reviennent ensemble à la version juste avant.

What a rollback does NOT undo :
- la base : elle reste telle quelle, chaque migration étant compatible avec la version précédente (D-145) ;
- une migration fautive : `make rollback TO=<n°>` efface ce qu'elle a ajouté, données comprises, à lancer par la personne ;
- les mises en ligne suivantes : elles sont suspendues jusqu'à ce qu'une version soit choisie à la main.

## Open points

Bloquaient la première mise en ligne, faite le 2026-12-27 :
- [x] Comptes Vercel et Turso à créer, variables à saisir (guide, étapes 2 à 4).

Bloquent l'ouverture à de vraies personnes, pas les comptes de test :
- [ ] Avis juridique sur le lien de lecture sans compte (D-97).
- [ ] Avis juridique sur le suivi de classe de mineurs (D-108, D-115).
- [ ] Contrat de traitement des données : offres payantes, ou serveur en France (architecture, section 8).
- [ ] Copie chiffrée quotidienne de la base chez un autre hébergeur (architecture, section 8).

À vérifier une fois en ligne :
- [ ] Installer l'app sur un vrai iPhone et un vrai Android (CA-99).
- [ ] Partager un deck avec une adresse e-mail est refusé, et l'app demande un pseudonyme (D-163).
- [ ] `CLIENT_IP_HEADER` : un visiteur ne peut pas le forger (guide, étape 4).
- [ ] `VERCEL=1` présent à l'exécution : le refus du mode développement en dépend, avec `PUBLIC_URL` (D-152).
- [ ] Premier administrateur nommé, code d'installation retiré (guide, étape 6).
- [ ] S'inscrire, puis se connecter ailleurs : le calcul de l'empreinte du mot de passe (D-164) est essayé dans Docker, pas chez Vercel.
- [ ] Version affichée : le site montre « dev » tant que `VERCEL_GIT_COMMIT_SHA` n'est pas lu (guide, étape 6).

## Guide pas à pas

> **`docker-compose.yml` ne sert pas à déployer.** Il lance l'app pour cette machine, en développement, avec le faux Google et un code d'installation public, ports ouverts sur `127.0.0.1` seulement (`BIND_ADDRESS`, #30). Le déploiement passe par Vercel et Turso, comme ci-dessous.

> **Comptes de test seulement.** Les offres gratuites de Vercel et de Turso n'ont pas de contrat de traitement des données, et celle de Vercel exclut l'usage commercial. Avant d'accueillir une vraie personne, voir [architecture.md](architecture.md), section 8.

### Ce qui est essayé, ce qui ne l'est pas

Le 2026-12-20, sans compte Vercel ni Turso, avec Vercel CLI 69.6.0 :

- `vercel.json` accepté par le schéma officiel ;
- site et API démarrés par `vercel dev --local` : `/api` va à l'API, le reste au site, qui joint l'API ;
- construction de l'API par `vercel build` sous Linux Intel, migration comprise, sur le serveur libre de Turso ;
- passage quotidien : refusé sans jeton, accepté avec ;
- migration et `make rollback` depuis un Mac, sur le serveur libre de Turso.

Le 2026-12-27, au premier déploiement (#138) :

| Constaté en ligne | Reste à vérifier |
|-------------------|------------------|
| Construction du site et de l'API en 2 min 19 s, base Turso à la migration `0029` | Temps de réponse |
| Fonctions des deux services dans la région `dub1` | — |
| `/api/health` répond `200`, le site s'affiche | `/api/docs` coupée ; `/api/internal/deadlines` sans jeton, que la protection du site arrête avant l'API |
| Passage quotidien lancé par `vercel crons run` : `200`, avec la protection du site | L'appel de 3 h UTC, sans personne |
| Inscription, puis nomination du premier administrateur | Connexion depuis un autre appareil |
| Aucune erreur 5xx dans la demi-heure qui a suivi | Retour à la version précédente |

### Les briques

| Brique | Où | Construite depuis | Région |
|--------|----|-------------------|--------|
| Site Next.js | Vercel, service `web` | `web/` | Dublin, `dub1` |
| API FastAPI | Vercel, service `api` | `api/` | Dublin, `dub1` |
| Migrations | Vercel, à la construction de l'API | `api/` | — |
| Passage quotidien | Tâche planifiée de Vercel | `vercel.json` | — |
| Base | Turso, moteur libSQL | — | Irlande, `aws-eu-west-1` |
| Connexion | L'app elle-même, avec un mot de passe (D-159) | — | — |

Le site et l'API forment **un seul projet** Vercel, avec une seule adresse (D-143). Ils se déploient et reviennent en arrière ensemble. Cette fonction de Vercel, *Services*, est encore en bêta.

### Avant de commencer

- Un compte [Vercel](https://vercel.com) (Hobby) et un compte [Turso](https://turso.tech) (Free).
- Docker, `make`, `curl`, `openssl`, Node (version de `web/.nvmrc`) et `pnpm`.
- Les outils en ligne de commande de Vercel et de Turso. Cette commande les installe dans le dossier `tools/` du projet, sans rien installer en global :

```bash
make deploy-tools
```

Le terminal doit ensuite savoir où les trouver. À lancer à la racine du dépôt, **dans chaque nouveau terminal** :

```bash
export PATH="$PWD/tools/bin:$PWD/tools/node_modules/.bin:$PATH"
```

Pour vérifier, `vercel --version` répond `69.6.0`, et `turso --version` répond `v1.0.34` :

```bash
vercel --version && turso --version
```

Aucun jeton ne va dans le dépôt, dans une PR ou dans une conversation avec un agent. Les commandes ci-dessous qui en manipulent un sont à lancer soi-même.

### 1. Ajouter `vercel.json`

À la racine du dépôt, ajouté le 2026-12-21. Son contenu :

```json
{
  "$schema": "https://openapi.vercel.sh/vercel.json",
  "regions": ["dub1"],
  "git": { "deploymentEnabled": { "**": false, "main": true } },
  "services": {
    "web": {
      "root": "web/",
      "framework": "nextjs",
      "bindings": [{ "type": "service", "service": "api", "format": "url", "env": "API_URL" }]
    },
    "api": {
      "root": "api/",
      "framework": "fastapi",
      "entrypoint": "src.learning_app_api.asgi:app",
      "buildCommand": "python -m learning_app_api.store.migrate"
    }
  },
  "rewrites": [
    { "source": "/api/(.*)", "destination": { "service": "api" } },
    { "source": "/(.*)", "destination": { "service": "web" } }
  ],
  "crons": [{ "path": "/api/internal/deadlines", "schedule": "0 3 * * *" }]
}
```

| Réglage | Pourquoi |
|---------|----------|
| `deploymentEnabled` | Seule `main` est mise en ligne. Sinon, chaque branche le serait aussi, migrations comprises |
| `bindings` | Donne au site l'adresse interne de l'API dans `API_URL`. Ne pas créer cette variable à la main |
| `entrypoint` | Avec `src.` : sans ce préfixe, Vercel ignore l'API sans message d'erreur |
| `buildCommand` | Met la base à jour avant la mise en ligne. Si la migration échoue, rien n'est mis en ligne |
| Ordre de `rewrites` | La première règle qui convient gagne : `/api` avant le reste |
| `crons` | Une fois par jour au plus avec l'offre gratuite, à un moment quelconque entre 3 h et 4 h UTC, après le changement de jour (D-136) |

### 2. Créer la base Turso

```bash
turso auth login
```

Le groupe fixe la région. L'offre gratuite n'en permet qu'un : s'il en existe déjà un (`turso group list`), vérifier qu'il est en Irlande.

```bash
turso group create learning-app --location aws-eu-west-1 --wait
```

```bash
turso db create learning-app --group learning-app --wait
```

Ne pas ajouter `--tursodb` : ce moteur est en bêta, et l'app a été essayée avec libSQL, celui par défaut.

L'adresse de la base, qui commence par `libsql://`, sert à l'étape 4 :

```bash
turso db show learning-app --url
```

### 3. Créer le projet Vercel

À la racine du dépôt, sur une branche qui contient `vercel.json` :

```bash
vercel login
```

```bash
vercel link
```

Créer **un seul** projet, à la racine, et refuser la création de projets séparés pour `web` et `api`. Le dossier `.vercel/` créé reste local : vérifier avec `git status` qu'il est ignoré.

Constaté le 2026-12-27, avec Vercel CLI 69.6.0 :

- `vercel link` propose de relier le dépôt GitHub, et échoue (« you need to install the GitHub integration first ») si [l'application GitHub de Vercel](https://github.com/apps/vercel) n'est pas installée sur le dépôt. Le projet est créé quand même : installer l'application, puis lancer `vercel git connect` (fin de l'étape 4) ;
- il ajoute `.vercel` et `.env*` à `.gitignore`. Ne pas garder ces lignes : ces fichiers sont déjà ignorés, et `.env*` ignorerait aussi un nouveau modèle `.example` ;
- il écrit un jeton de Vercel dans `.env.local`. L'app ne s'en sert pas : le retirer.

La branche de production doit être `main`, alors que la branche par défaut du dépôt est `dev` : le vérifier dans les réglages du projet.

Ouvrir ensuite le projet sur [vercel.com](https://vercel.com), « Settings », « Domains ». L'adresse du site y est, par exemple `mon-projet.vercel.app`. Si la liste est encore vide, ajouter une adresse libre qui finit par `.vercel.app` (à vérifier au premier déploiement). Noter l'adresse : elle sert à l'étape 4.

### 4. Enregistrer les variables

Variables de l'environnement **Production** :

| Variable | Valeur | Type |
|----------|--------|------|
| `PUBLIC_URL` | Adresse du site, en `https://`, notée à l'étape 3 | Config |
| `DATABASE_URL` | Adresse donnée à l'étape 2 | Config |
| `DATABASE_AUTH_TOKEN` | Jeton de la base | Secret |
| `SESSION_SECRET` | Aléatoire, 32 caractères au moins | Secret |
| `CRON_SECRET` | Aléatoire, 32 caractères au moins, différent du précédent | Secret |
| `CLIENT_IP_HEADER` | `x-vercel-forwarded-for` | Config |
| `INSTALL_CODE` | Aléatoire, 32 caractères au moins, différent des deux précédents. Nomme le premier administrateur (étape 6), puis se retire | Secret |

`CLIENT_IP_HEADER` sert à limiter les requêtes par adresse ; sans lui, l'app refuse de démarrer en production (#32), et une écriture qui arrive sans cet en-tête est comptée avec toutes celles qui n'en ont pas. La documentation de Vercel ne garantit pas qu'un visiteur ne puisse pas écrire lui-même cet en-tête. À vérifier une fois en ligne : l'envoyer soi-même avec `curl`, 3 001 écritures avec des valeurs différentes doivent quand même être refusées.

En-têtes de sécurité (#29) : sur Vercel, `/api` va droit à l'API, qui envoie elle-même `Content-Security-Policy`, `X-Content-Type-Options`, `Referrer-Policy` et, en production, `Strict-Transport-Security`. Le site envoie aussi `Strict-Transport-Security`. À vérifier une fois en ligne : `curl -sI https://<adresse>/api/version` et `curl -sI https://<adresse>/` montrent ces en-têtes.

Ne pas définir `APP_ENV` ni `AUTH_MODE` : leurs valeurs par défaut, `production` et `password`, sont les seules acceptées en ligne (D-85, D-159). On n'y partage donc que par pseudonyme : aucune adresse n'est vérifiée (D-163). Rien n'est à régler chez Google. Sur Vercel, ou avec une `PUBLIC_URL` qui n'est pas sur la machine, l'app refuse de démarrer en développement (#34). Les autres réglages de [`.env.example`](../.env.example) sont facultatifs ; les ports n'y servent pas.

Copier le modèle [`.env.vercel.example`](../.env.vercel.example), qui explique chaque variable. Git ignore la copie :

```bash
cp .env.vercel.example .env.vercel
```

La remplir dans un éditeur. Le jeton de la base se crée avec :

```bash
turso db tokens create learning-app
```

`SESSION_SECRET` et `CRON_SECRET` restent vides : le script les crée. **Le code d'installation, lui, se crée à la main** : il faudra le saisir dans l'app, et Vercel ne le remontre plus. L'afficher, le copier dans le fichier et **le ranger dans son gestionnaire de mots de passe** :

```bash
openssl rand -hex 32
```

L'enregistrer dès maintenant, avant le premier déploiement, évite d'en refaire un à l'étape 6. Contrôler ensuite le fichier, sans rien envoyer :

```bash
./tools/vercel-env.sh --check
```

Puis enregistrer les variables. Le script refait le contrôle et n'envoie rien s'il trouve une erreur. Il n'affiche jamais une valeur, et ne remplace pas une variable déjà dans Vercel :

```bash
./tools/vercel-env.sh
```

Essayé avec un vrai compte le 2026-12-27 : les sept variables sont enregistrées en Production. `--check` seul n'envoie rien. Vérifier dans Vercel, « Settings », « Environment Variables », qu'elles sont toutes là, avec le bon type. Supprimer ensuite `.env.vercel`, qui contient des secrets.

#### Sans le script

Une variable à la fois. Ces trois commandes créent un secret et l'enregistrent sans l'afficher :

```bash
turso db tokens create learning-app | tr -d '\n' | vercel env add DATABASE_AUTH_TOKEN --environment production --type secret
```

```bash
openssl rand -hex 32 | tr -d '\n' | vercel env add SESSION_SECRET --environment production --type secret
```

```bash
openssl rand -hex 32 | tr -d '\n' | vercel env add CRON_SECRET --environment production --type secret
```

Le code d'installation, créé comme plus haut, se colle quand cette commande le demande :

```bash
vercel env add INSTALL_CODE --environment production --type secret
```

Les autres se saisissent de la même façon, ou dans l'interface de Vercel :

```bash
vercel env add PUBLIC_URL --environment production --type config
```

#### Relier le dépôt

Relier enfin le projet au dépôt GitHub :

```bash
vercel git connect
```

### 5. Mettre en ligne

1. Dans Vercel, « Settings », « Build and Deployment », « Deployment Checks » : ajouter les contrôles GitHub de la CI. La nouvelle version n'est alors servie que s'ils passent.
2. Ouvrir une PR de `dev` vers `main`, la relire et la fusionner sur GitHub.
3. Vercel construit l'API, met la base à jour, construit le site, puis met le tout en ligne.

La base est mise à jour pendant la construction, donc avant la fin de ces contrôles. C'est sans danger tant que chaque migration reste compatible avec la version précédente (D-145).

Pendant les essais, l'option « Vercel Authentication » sur « All Deployments » (« Deployment Protection ») réserve le site aux personnes qui ont accès au projet Vercel. Le passage quotidien marche avec elle : lancé par `vercel crons run`, il répond `200`.

### 6. Vérifier

Remplacer l'adresse par celle du site :

```bash
curl -i https://mon-projet.vercel.app/api/health
```

Avec « Vercel Authentication », `curl` ne reçoit qu'une redirection `302` : ouvrir l'adresse dans un navigateur connecté à Vercel.

| Contrôle | Attendu |
|----------|---------|
| `/api/health` | `200` et `{"status":"ok"}` : la base répond et elle est à jour |
| Page d'accueil | S'affiche, sans erreur dans la console du navigateur |
| `/api/internal/deadlines` sans jeton | `401` |
| `/api/docs` | `404` : la documentation de l'API est coupée en production |
| Vercel, détail du déploiement | Les fonctions sont dans la région `dub1` |
| `vercel crons run /api/internal/deadlines`, puis les journaux ci-dessous | Un appel, réponse `200` |

Les journaux donnent le chemin et la réponse (`httpStatus`) de chaque requête. Avec l'offre gratuite, 55 minutes en arrière sont acceptées, 2 heures sont refusées. `edgeNetworkRegion` est l'entrée du réseau de Vercel, pas la région des fonctions :

```bash
vercel logs requests --environment production --since 30m --json
```

#### Nommer le premier administrateur

Sans administrateur, personne ne traite les signalements des decks publics (D-14, D-73). Un seul suffit (D-161).

1. S'inscrire dans l'app, avec le compte qui aura le rôle.
2. Ouvrir `/me/administrator`. Aucun lien n'y mène dans l'app.
3. Vérifier le nom affiché, puis saisir le code d'installation de l'étape 4.
4. Vérifier que « Moi » montre « Modération », et que `/moderation` reste introuvable avec un autre compte.
5. Retirer la variable. Le code a servi, il ne nomme plus personne :

```bash
vercel env remove INSTALL_CODE --environment production
```

**Nommer quelqu'un d'autre**, ou retrouver un administrateur si le seul a perdu son compte : créer un nouveau code comme à l'étape 4, puis redéployer. Une variable n'est lue qu'au déploiement : passer par Vercel (« Redeploy » sur le dernier déploiement de production ; le chemin exact, et le fait qu'il prenne la nouvelle valeur, sont à vérifier dans l'interface), plutôt que `vercel --prod`, qui enverrait les fichiers locaux sans passer par `main`. L'administrateur déjà là garde son rôle.

**Un code tout neuf est refusé ?** Quelqu'un l'a peut-être utilisé avant : l'app répond comme pour un code faux. Lister les administrateurs, à lancer soi-même :

```bash
turso db shell learning-app "SELECT users.pseudonym FROM administrators JOIN users ON users.id = administrators.user_id"
```

Retirer le rôle à l'un d'eux, en remplaçant le pseudonyme. L'effet est immédiat :

```bash
turso db shell learning-app "DELETE FROM administrators WHERE user_id = (SELECT id FROM users WHERE pseudonym = 'son_pseudo')"
```

Créer ensuite un nouveau code et redéployer, comme ci-dessus : le précédent a déjà servi. Si `INSTALL_CODE` est encore dans Vercel, ajouter `--force` à la commande `vercel env add INSTALL_CODE` de l'étape 4.

**Manque connu** : le site et `/api/version` affichent « dev ». La version vient de `APP_VERSION` et `APP_COMMIT`, que Vercel ne remplit pas ; il fournit `VERCEL_GIT_COMMIT_SHA`. D-122 demande donc un petit changement de code. En attendant, le commit en ligne se lit dans Vercel.

### 7. Revenir en arrière

**L'app d'abord.** Dans Vercel, « Instant Rollback » sur le déploiement en production. Le site et l'API reviennent ensemble ; la base reste telle quelle et rien n'est perdu (D-145). À savoir :
- l'offre gratuite ne permet de revenir qu'à la version juste avant ;
- les variables d'environnement reviennent à leur valeur de l'époque. Un code d'installation déjà utilisé reste refusé, mais un code jamais utilisé remarcherait ;
- si cette version date d'avant un changement de `SESSION_SECRET`, les codes de secours créés depuis ne marchent plus. Remettre la nouvelle valeur juste après : elle est restée dans Vercel, il suffit de redéployer cette version, puis de la choisir à la main (« Manage », ou `vercel promote`) ;
- les fusions suivantes ne sont plus mises en ligne, jusqu'à ce qu'une version soit choisie à la main (« Manage », ou `vercel promote`).

**La base, seulement si la migration est fautive.** Cela efface ce que la migration a ajouté, données comprises. Défaire la migration `0029` retire tous les administrateurs et oublie les codes d'installation utilisés : mettre un nouveau code, ou aucun. À faire avec la version du code qui contient cette migration, avant de remettre l'ancienne version de l'app.

Créer d'abord un fichier `.env.turso` à la racine, avec `DATABASE_URL` (étape 2) et `DATABASE_AUTH_TOKEN`. Vercel ne montre plus le jeton enregistré à l'étape 4 : en créer un autre avec `turso db tokens create learning-app`. Git ignore ce fichier ; le supprimer ensuite. Puis, dans un même terminal :

```bash
export DOCKER_DEFAULT_PLATFORM=linux/amd64 COMPOSE_ENV_FILES=.env.turso COMPOSE_PROJECT_NAME=learning-app-online APP_VERSION=online
```

```bash
docker compose build api
```

```bash
make rollback TO=0001
```

La première ligne est nécessaire sur un Mac : le pilote de Turso n'existe que pour Linux sur processeur Intel ou AMD (D-144). Elle donne aussi un nom à part, pour ne pas toucher à l'app locale. Sans `make rollback`, `docker compose run --rm migrate python -m learning_app_api.store.migrate --online` applique à la main les migrations manquantes. Fermer le terminal à la fin, pour ne pas rester branché sur la base en ligne.

**Les données.** Turso garde 24 heures d'historique avec l'offre gratuite. La restauration crée une autre base (heure en UTC) :

```bash
turso db create learning-app-restored --from-db learning-app --timestamp 2026-12-20T10:00:00Z --wait
```

Il faut ensuite un nouveau jeton, changer `DATABASE_URL` et `DATABASE_AUTH_TOKEN` dans Vercel, puis redéployer. Garder l'ancienne base jusqu'à la vérification. Une base restaurée oublie les codes d'installation utilisés depuis : mettre un nouveau code, ou aucun. Elle remet aussi les mots de passe et les codes de secours de ce moment-là : demander aux personnes qui ont changé leur mot de passe depuis de le changer à nouveau.

### 8. Changer un secret

Une variable modifiée ne compte qu'au déploiement suivant.

- **Avec le script de l'étape 4** : remplir `.env.vercel`, puis `./tools/vercel-env.sh --replace`, puis redéployer. Les variables remplies remplacent celles de Vercel ; un `SESSION_SECRET` ou un `CRON_SECRET` vide garde l'ancien. Pour `SESSION_SECRET`, le script demande une confirmation. Le fichier doit être complet, avec un nouveau jeton de la base : pour changer un seul secret, les commandes ci-dessous sont plus courtes.
- **`SESSION_SECRET`, `CRON_SECRET`, sans le script** : même commande qu'à l'étape 4 avec `--force`, puis redéployer.
- **Changer `SESSION_SECRET` rend tous les codes de secours illisibles** (D-165) : aucun ne marche plus. Une personne qui a aussi oublié son mot de passe perd son compte. Deux cas :
  - **le secret a fuité** : le changer et redéployer tout de suite, puis prévenir les personnes ;
  - **il n'a pas fuité** : ne pas le changer sans raison. S'il le faut, prévenir les personnes avant.

  Dans les deux cas, leur dire de demander de nouveaux codes après le changement, dans « Mon profil », « Mes codes de secours ».
- **Les codes d'installation déjà utilisés**, eux, restent refusés quand `SESSION_SECRET` change (D-166).
- **Jeton de la base** : créer et enregistrer le nouveau, avec `--replace` ou `--force`, redéployer, vérifier `/api/health`. En cas de fuite, annuler d'abord les anciens avec `turso db tokens invalidate learning-app` : l'app est coupée jusqu'au redéploiement.

### 9. Dépannage

| Symptôme | Cause probable |
|----------|----------------|
| `/api` répond 502, « not running », ou le service `api` n'apparaît pas | `entrypoint` sans `src.` |
| La construction de l'API s'arrête sur une erreur de `Settings` | Une variable manque ou est refusée. Le message la nomme, sans afficher sa valeur |
| `/api/health` répond `database_unavailable` | Adresse ou jeton de la base |
| `/api/health` répond `database_outdated` | La migration n'a pas tourné : lire le journal de construction de l'API |
| « Ce code ne marche pas » sur `/me/administrator` | `INSTALL_CODE` absente de Production, pas redéployée depuis, ou code déjà utilisé (étape 6) |
| Le passage quotidien répond `401` | `CRON_SECRET` absent de Production, ou changé sans redéployer |
| L'installation du site échoue sur la version de `pnpm` | Ajouter `ENABLE_EXPERIMENTAL_COREPACK=1` pour imposer celle de `package.json` |
| Une branche n'est pas mise en ligne | Voulu : seule `main` l'est |
| `import libsql` échoue sur un Mac | Voir l'étape 7 : passer par l'image Linux Intel |

Pour essayer `vercel.json` sans compte ni déploiement, avec les variables de `make dev-api` et une base déjà créée :

```bash
vercel dev --local
```

### Essayer une autre branche en ligne

Pas prévu au départ. Il faut pour cela une seconde base Turso, jamais celle de production, toutes les variables dans l'environnement **Preview**, et la branche autorisée dans `deploymentEnabled`.

### Sources

Consultées le 2026-12-20.

- Vercel : [services](https://vercel.com/docs/services), [Python](https://vercel.com/docs/functions/runtimes/python), [limites](https://vercel.com/docs/functions/limitations), [régions](https://vercel.com/docs/functions/configuring-functions/region), [tâches planifiées](https://vercel.com/docs/cron-jobs/manage-cron-jobs), [variables](https://vercel.com/docs/environment-variables), [contrôles avant mise en ligne](https://vercel.com/docs/deployment-checks), [retour en arrière](https://vercel.com/docs/instant-rollback), [branches déployées](https://vercel.com/docs/project-configuration/git-configuration)
- Turso : [outil en ligne de commande](https://docs.turso.tech/cli/introduction), [créer une base](https://docs.turso.tech/cli/db/create), [jetons](https://docs.turso.tech/cli/db/tokens/create), [restauration](https://docs.turso.tech/features/point-in-time-recovery), [moteurs](https://docs.turso.tech/turso-cloud)
