# TAD · Learning App

Comment l'app est construite. Ce qu'elle doit faire est dans [INTENT.md](../INTENT.md) ; le pourquoi de chaque choix, dans [DECISIONS.md](../DECISIONS.md) (D-xx). En cas d'écart, l'intention l'emporte.

| Version | Date | Changement |
|---------|------|------------|
| 0.40 | 2026-12-21 | Revue de la PR 36 (#37 à #41) : les signalements d'un deck suivent son rôle de créateur ; une note Anki sans texte est lue vide ; une note va dans le deck de sa première carte ; section 9 et modes à jour pour D-152 (`CLIENT_IP_HEADER`, `VERCEL`). |
| 0.39 | 2026-12-21 | Contrôle de sécurité avant production (#31 à #35) : lecture Anki bornée en entier (notes comptées avant d'être chargées) ; `CLIENT_IP_HEADER` obligatoire en production ; `reports.deck_creator_id` (migration 0025) ; mode développement refusé en ligne (`VERCEL`, `PUBLIC_URL` hors de la machine). |
| 0.38 | 2026-12-21 | Contrôle de sécurité, #26 : l'analyse d'un fichier importé croît avec sa longueur, jamais avec son carré ; une collection Anki n'est lue que dans ses tables, sans fonction de schéma non sûre, et dans un temps limité (`IMPORT_MAX_SECONDS`, code `anki_too_slow` au-delà) ; sans usage anonyme, la personne est contrôlée avant la lecture du fichier. |
| 0.37 | 2026-12-21 | Revue de la PR 20 : une étiquette qu'un lien de lecture montre compte comme un dossier partagé (#21) ; retour en arrière des migrations 0013 et 0016 qui efface aussi ce qui dépend des lignes effacées (`store/cascade.py`, #22) ; exporter demande un compte (D-148, #23) ; le paquet Anki (zip, zstd, base SQLite) passe dans `store/anki_package.py`, `domain` ne garde que ce qui devient une carte, et les codes de groupe reçoivent leur hasard (#25). |
| 0.36 | 2026-12-20 | Lot 29 : suppression de compte en deux temps (`account_deletions`, `services/account_deletion.py`) : compte déconnecté partout et désactivé (`visitor` refuse `account_being_deleted`, seul `leaving_visitor` lit le profil et annule) ; à la fin du délai `ACCOUNT_DELETION_DAYS`, étape quotidienne `accounts` : lignes personnelles effacées d'après les clés étrangères, compte gardé comme pierre tombale sans donnée personnelle, succession proposée tout de suite à la personne suivante (`transfers.succession`), objet effacé si personne ne reste ; affichage « barré, suppression en cours » et « succession en cours » (D-80) non fait |
| 0.35 | 2026-12-20 | Lot 28 : transmission du rôle de créateur (`transfers`, `services/transfers.py`, ordre de succession en code pur `domain/access/succession.py`) : le destinataire accepte, le créateur garde le rôle et peut annuler jusque-là, puis reste propriétaire ; après un refus ou un délai dépassé, la personne préconisée est indiquée puis sollicitée d'office ; réglages `TRANSFER_ACCEPT_DAYS` et `TRANSFER_CREATOR_REPLY_DAYS` ; délai par deck ou par label (D-67) non fait, la valeur de l'instance s'applique |
| 0.34 | 2026-12-20 | Lot 27 : exports (`services/exports.py`, `domain/exports/anki.py`) : mes données en JSON envoyé au fil de l'eau (`GET /api/me/export`), un deck lisible en `.apkg` de l'ancien format (`GET /api/decks/{id}/anki`) ; fabriqués à la demande, jamais gardés ; relus par notre propre lecteur Anki dans les tests, pas encore par le vrai Anki |
| 0.33 | 2026-12-20 | Lot 26 : import Anki (`domain/imports/anki.py`, `POST /api/imports/anki`) : trois versions du `.apkg` lues avec la bibliothèque standard (`zipfile`, `compression.zstd`, `sqlite3` en lecture seule), taille décompressée limitée par `IMPORT_MAX_UNPACKED_MB` ; types de notes reconnus à leur structure ; un deck par sous-deck, créé tout de suite, sans aperçu ; paquets d'essai écrits par `tests/anki_files.py`, pas encore un vrai fichier d'Anki |
| 0.32 | 2026-12-20 | Lot 25 : signalements et modération (`reports`, `report_comments`, `catalog_removals`, `services/reports.py`) : administrateurs par `ADMIN_GOOGLE_IDS`, seul rôle d'instance, sans droit sur les decks privés ; le créateur ne voit jamais l'auteur ni le texte d'un signalement ; réglage `REPORT_DAYS` |
| 0.31 | 2026-12-20 | Lot 24 : decks publics (`deck_publications`, `deck_private_graces`, `services/catalog.py`) : lecture par tout compte (`Origin.PUBLIC`), listé seulement une fois ajouté, retour en privé différé ou immédiat ; recherche du catalogue sans majuscules ni accents faite en Python sur les decks publics, pas en FTS5 ; réglage `DECK_PRIVATE_GRACE_DAYS` |
| 0.30 | 2026-12-20 | Lot 23 : suivi de classe (`group_teachers`, `progress_stops`, `services/class_tracking.py`) : déclaration du propriétaire, progression partagée par défaut et arrêtable, évolution semaine par semaine recalculée depuis l'historique des notes en code pur (`domain/review/history.py`), jamais une note ; le réglage de la liste collée prend le nom du TAD, `MEMBER_LIST_MAX` |
| 0.29 | 2026-12-20 | Lot 22 : liens d'entrée dans un groupe (`group_links`, `group_link_uses`, `services/group_links.py`) : code de 8 caractères sans ambiguïté lu en code pur (`domain/groups/codes.py`), limité en utilisations, en jours ou les deux, avec ou sans validation ; réglages `INVITE_LINK_DAYS`, `INVITE_LINK_USES` |
| 0.28 | 2026-12-20 | Lot 21 : partage avec un groupe : `grants.group_id`, droit atteint par l'appartenance (`Origin.GROUP`), seul un responsable du groupe qui gère l'objet partage ; la modération ne donne aucun droit sur les objets |
| 0.27 | 2026-12-20 | Lot 20 : groupes (`memberships`, `group_invitations`, `services/groups.py`) : responsables = créateur et modérateurs, liste collée lue en code pur (`domain/groups/invitees.py`), invitation acceptée ou sans suite ; réglage `GROUP_INVITEES_MAX` |
| 0.26 | 2026-12-20 | Lot 19 : liens de lecture (`reading_links`, `reading_link_uses`, `services/reading_links.py`) : empreinte du secret seulement, chemin de lecture `link` dans `reach_of`, désactivés avec l'usage sans compte ; réglages `READING_LINK_DAYS` et `READING_LINK_USES` |
| 0.25 | 2026-12-20 | Lot 18 : suivre un dossier (`review_sources.label_id`) : ses decks entrent dans les révisions tant qu'on l'atteint, notification `folder_deck_added` |
| 0.24 | 2026-12-20 | Lot 17 : dossiers : étiquette partagée (`services/folders.py`), ranger exige la gestion de l'objet et l'édition du dossier, refus `label_holds_others`, sortie des objets rangés par d'autres quand le partage cesse, un nom ne range jamais dans un dossier (`label_is_folder`) |
| 0.23 | 2026-12-20 | Lot 16 : `decks.erase_at` et `decks.kept` ; un deck supprimé ne se lit plus passé sa date, même avant la tâche quotidienne |
| 0.22 | 2026-12-20 | Lot 15 : `notifications` (type et paramètres, jamais une phrase), `notification_settings`, `card_error_reports` ; effacées après `NOTIFICATION_DAYS` |
| 0.21 | 2026-12-20 | Lot 14 : `cards.copied_from`, `decks.copied_from`, `users.shared_cards_added_at` ; une carte partagée seule ne montre jamais le nom de son deck |
| 0.20 | 2026-12-20 | Lot 13 : tables `card_editors` et `card_deletions`, colonnes `cards.version` et `cards.deleted_at` ; une carte supprimée n'est vue par aucune requête (`store/session.py`) |
| 0.19 | 2026-12-20 | Lot 12 : table `shared_suspensions` ; une carte suspendue pour tous n'entre dans aucun mode |
| 0.18 | 2026-12-20 | Lot 11 : tables `grants`, `invitations`, `review_sources` et `review_exclusions` ; une invitation par adresse reste en attente jusqu'à l'ouverture, avec ou sans compte |
| 0.17 | 2026-12-20 | Lot 10 : connexion par `httpx` et `joserfc` au lieu d'`authlib` ; limites par minute, sur les écritures ; réglages `RATE_LIMIT_*`, `CLIENT_IP_HEADER`, `PSEUDONYM_MAX_CHARS` |
| 0.16 | 2026-12-20 | Lot 8 : notes gardées sur l'appareil et envoyées avec leur âge (`age_seconds`) ; colonne `meaning_changed_at` ; manifeste et icônes |
| 0.15 | 2026-12-20 | Lot 7 : examens (`exams`, `exam_targets`) : plan calculé par `domain/review/exam.py`, jamais enregistré ; `EXAM_MAX_DAYS` |
| 0.14 | 2026-12-20 | Lot 6 : étiquettes personnelles (`labels`, `label_items`), étiquettes publiques préparées (`public_tags`), source de révision « étiquette » |
| 0.13 | 2026-12-20 | Lot 5 : types de cartes (colonne `kind`), parties déduites du texte ; pour une carte à trous, le verso porte le complément ; `react-markdown` et `remark-breaks` affichent les cartes |
| 0.12 | 2026-12-20 | Lot 3 : import CSV, TSV et Markdown ; table `import_drafts` ; `IMPORT_MAX_MB` de 1 à 10, car le relais du site coupe à 10 Mo ; le HTML d'un fichier est converti par la bibliothèque standard, qui n'en garde que le texte et quelques marques |
| 0.11 | 2026-12-20 | Lot 4 : révision du jour, apprendre, bachoter ; cartes suspendues ; nombre de cartes nouvelles gardé sur la personne. Une session compte 1 000 cartes au plus quand on en choisit la taille. |
| 0.10 | 2026-12-20 | Lot 2 : planification des cartes, notes et annulation. Plus de table `review_items` (D-147) ; l'identifiant d'une note est unique par personne. |
| 0.9 | 2026-12-20 | Lot 1 : premières tables, session sans compte, contrôle de l'origine d'une écriture, tests dans un navigateur (`make test-e2e`). `DECK_NAME_MAX_CHARS` ajouté. |
| 0.8 | 2026-12-20 | Lignes d'en-tête des fichiers CSV (D-146), voir [format-import.md](format-import.md). |
| 0.7 | 2026-12-20 | Retour en arrière d'une migration (D-145). Règles par couche dans `.claude/rules/`. |
| 0.6 | 2026-12-20 | Architecture du site en place : `/api` relayé par `proxy.ts`, CSP à nonce, `next-intl`, types générés. |
| 0.5 | 2026-12-20 | Architecture de l'API en place : connexion directe à Turso (D-144), migrations dans `store/`, `DATABASE_AUTH_TOKEN`. |
| 0.4 | 2026-12-20 | Vercel et Turso pour commencer (D-140 à D-143) : SQLite partout, plus de service d'entrée, de conteneur de base ni de travail en arrière-plan. |
| 0.3 | 2026-12-20 | Vercel, Turso et Supabase étudiés. Évolution de chaque élève dans le suivi (D-139). Réglages incohérents refusés au démarrage. |
| 0.2 | 2026-12-20 | Offres gratuites étudiées (D-135). Journée à 2 h UTC, progression du compte, historique d'un an (D-136 à D-138). Question Q-47. |
| 0.1 | 2026-12-20 | Première rédaction. Décisions D-124 à D-134, questions Q-44 à Q-46. |

Trois marques reviennent dans ce document :
- **vérifié** : essayé ou lu à la source le 2026-12-20 ;
- **à vérifier** : choix retenu, pas encore essayé, avec le lot où l'essayer ;
- **défaut** : valeur de configuration, modifiable sans toucher au code (section 9).

## 1. Vue d'ensemble

```mermaid
flowchart LR
  N[Navigateur] -->|/api| A[api<br/>FastAPI]
  N -->|le reste| W[web<br/>Next.js]
  W -->|contrat OpenAPI| A
  A --> D[(SQLite<br/>fichier ou Turso)]
  A -.->|connexion| G[Google ou mock]
  P[Passage quotidien] -.-> A
```

| Partie | En local et en CI | Sur Vercel |
|--------|-------------------|------------|
| `web` | Conteneur `learning-app-web` | Service Next.js |
| `api` | Conteneur `learning-app-api` | Service Python, en Irlande (`dub1`) |
| Base | Fichier SQLite dans un volume Docker | Turso, en Irlande (`aws-eu-west-1`) |
| Migrations | Conteneur `migrate`, lancé avant l'API | Avant la mise en ligne (à vérifier en phase 8) |
| `/api` vers l'API | `web/proxy.ts` | Règle `rewrites` de `vercel.json` |
| Passage quotidien | `make deadlines` | Tâche planifiée de Vercel |

Le code est le même partout ; seules les variables changent. Les *services* de Vercel, qui réunissent le site et l'API dans un projet, sont encore en bêta. S'ils posent problème, deux projets séparés avec la même règle `/api` les remplacent.

**Une seule adresse** évite d'ouvrir l'API à d'autres sites (pas de CORS) et garde la session dans un cookie (D-143). Toutes les routes de l'API commencent par `/api`.

**Limites de Vercel à respecter partout**, pour qu'un essai local se comporte comme en ligne :
- une requête de 4,5 Mo au plus, donc un fichier importé de 4 Mo au plus ;
- une réponse de 4,5 Mo au plus, sauf envoyée au fil de l'eau : c'est le cas des exports ;
- 5 minutes au plus par requête ;
- rien ne reste en mémoire ni sur le disque entre deux requêtes.

**Pas de stockage de fichiers** en première version (D-125). Un fichier importé est lu, puis supprimé ; un export n'est jamais gardé. Garage et l'API S3 (D-27) arriveront avec les images et les sons (P-3).

## 2. Découpage du code

### API

```
api/
  src/learning_app_api/
    asgi.py       point d'entrée du serveur
    main.py       assemble l'app
    config.py     lit les réglages, refuse de démarrer si l'un d'eux ouvre une faille (section 7)
    domain/       règles pures : review/, access/, cards/, imports/, succession/
    services/     cas d'usage : une transaction, les droits, les règles, la base
    store/        tables SQLAlchemy, requêtes et migrations (Alembic)
    routes/       routes FastAPI, modèles d'entrée et de réponse
    auth/         Google, mock, sessions, et qui peut appeler chaque route
    deadlines/    passage quotidien
  tests/          même découpage que src/
```

| Partie | Peut importer | N'importe jamais |
|--------|---------------|------------------|
| `domain` | rien d'autre que Python, `fsrs`, `charset-normalizer` | FastAPI, SQLAlchemy, `services`, `store`, `routes` |
| `store` | `domain`, `config` | `services`, `routes` |
| `services` | `domain`, `store`, `config` | `routes`, FastAPI |
| `auth` | `services`, `domain` | `store` directement, `routes` |
| `routes`, `deadlines` | `auth`, `services`, `domain` | `store` directement |

`import-linter` vérifie ce tableau dans `make check-api`. L'accès à la base est synchrone (SQLAlchemy 2) : plus simple à lire et à tester, et FastAPI exécute ces routes dans des threads.

### Site

```
web/
  app/            routes et écrans
  components/ui/  boutons, champs, cartes : le design system
  lib/api/        client généré depuis le contrat, jamais modifié à la main
  lib/offline/    notes en attente de réseau
  i18n/           choix de la langue
  messages/       fr.json, en.json
  proxy.ts        en-tête CSP et son nonce, relais de /api
```

- **Premier affichage** par le serveur Next.js, qui appelle l'API avec le cookie de la personne. Ensuite, le navigateur appelle `/api`.
- **Textes** par `next-intl`, sans langue dans l'URL : le choix enregistré, sinon la langue du navigateur (D-87). Un test échoue si une clé manque dans une langue, et `eslint` refuse un texte écrit en dur.
- **Markdown** affiché par `react-markdown`, qui n'exécute pas le HTML contenu dans une carte.
- **PWA** : un manifeste et des icônes, sans *service worker* en première version. À vérifier sur iOS et Android au lot concerné (CA-99).

### Contrat entre les deux

`make contract` fait écrire `openapi.json` par l'API ; `openapi-typescript` en tire les types, `openapi-fetch` fait les appels. Les deux fichiers générés sont versionnés, et `make check` échoue s'ils ne sont pas à jour (D-131).

## 3. Données

Identifiants : UUID version 7, créés par Python 3.14 (`uuid.uuid7()`). Dates en UTC. Les contraintes importantes sont dans la base (unicité, clés étrangères), pas seulement dans le code.

**SQLite partout** (D-141). Essai du 2026-12-20, avec le même code, sur un fichier local et sur le serveur libre de Turso : transactions, clés étrangères, effacement en cascade, 20 entrées simultanées sur un lien de 5 places, recherche sans accents et migration donnent le même résultat. Reste à vérifier avec un vrai compte Turso : les temps de réponse et la durée maximale d'une transaction.

Le connecteur est le point faible :
- le connecteur publié, `sqlalchemy-libsql`, date de mai 2025 et ne s'installe pas avec Python 3.14 : notre code relie directement SQLAlchemy au pilote `libsql` (D-144) ;
- ce pilote ne traite qu'un appel à la fois par processus : une seule écriture est lancée à la fois, sinon elles se bloquent ;
- son serveur annule une transaction après 5 secondes (vérifié sur le serveur local) ; la durée d'un import de 10 000 cartes est à vérifier à ce lot ;
- avec Python 3.14, le pilote ne s'installe que sous Linux sur processeur Intel ou AMD, pas sur un Mac. Il ne sert donc que sur Vercel et dans la CI ; en local, Python lit directement le fichier ;
- il signale une contrainte refusée par une erreur générique, que notre code traduit.

Tout cela tient dans `store/engine.py`. La CI lance les tests de l'API deux fois : sur un fichier et sur le serveur de Turso (`make test-turso`).

**Écrire à plusieurs.** SQLite n'accepte qu'une écriture à la fois. Les transactions restent donc courtes, et une limite se vérifie dans la même instruction que l'écriture (« prends une place s'il en reste »).

| Domaine | Tables | À retenir |
|---------|--------|-----------|
| Personnes | `users`, `sessions` | Une session sans compte est une ligne `users` de type `guest`, sans profil. Elle crée et révise avec le même code qu'un compte |
| Contenu | `decks`, `cards`, `card_editors` | `creator_id` sur chaque objet, toujours rempli. Une carte donne une ou plusieurs cartes à réviser (recto, verso, une par trou), désignées par la carte et sa partie (D-147) |
| Révision | `progress`, `review_log`, `card_suspensions`, `review_sources`, `review_exclusions`, `exams`, `exam_targets` | `progress` a une ligne par personne et par carte à réviser. Pas de ligne : carte nouvelle. Remettre à zéro : supprimer la ligne |
| Droits | `grants` | Un sujet (personne ou groupe), un droit, un objet (deck, carte ou label), qui l'a donné et quand |
| Labels | `labels`, `label_items`, `memberships`, `moderators`, `class_tracking` | `labels.kind` vaut `objects` ou `people`, et ne change jamais. Un label d'objets est un dossier dès qu'un droit est donné dessus ; ce n'est pas stocké, donc jamais faux |
| Invitations | `invitations`, `invite_links`, `join_requests`, `reading_links`, `reading_link_uses` | `reading_link_uses` est unique par lien et par session : revenir ne compte pas deux fois (D-119) |
| Transmission | `transfers` | Au plus une en cours par objet |
| Catalogue | `public_tags`, `reports`, `report_messages`, `appeals` | L'étiquette publique est unique par deck, sur une clé sans majuscules, accents ni espaces en trop (D-111) |
| Messages | `notifications`, `notification_settings`, `card_error_reports` | Un type et des paramètres, jamais une phrase : le site traduit (D-86) |
| Imports | `import_drafts` | Voir la section 5 |

**Recherche** (catalogue, cartes d'un deck, étiquettes publiques) : FTS5, intégré à SQLite, sans moteur de recherche à part. Elle ignore les majuscules et les accents (vérifié).

**Deux personnes modifient la même carte.** Chaque carte a un numéro de version. Le site le renvoie à l'enregistrement ; s'il a changé, l'API répond 409 et le site montre les deux textes.

**Changement de sens** (D-51, D-104) : dans la même transaction, la carte est modifiée et toutes les lignes `progress` de ses cartes à réviser sont supprimées.

**Une session sans compte devient un compte** (D-45) : ses decks, cartes, labels et sa progression changent de propriétaire dans une seule transaction, et la ligne `guest` disparaît. Si la même carte a été révisée des deux côtés, par un lien de lecture, la progression du compte est gardée (D-137).

## 4. Droits

Le modèle est ReBAC (D-39), calculé par notre code, sans service externe (D-127).

**Les chemins ont une longueur bornée.** Un label ne contient pas de label. Le chemin le plus long est donc connu : personne → groupe → dossier → deck → carte. Pas de récursion, ni de cycle possible.

Le calcul se fait en deux temps :
1. `store` lit en une requête tous les chemins entre une personne et un ou plusieurs objets. Il ne décide rien.
2. `domain/access` prend ces chemins et rend le droit effectif et son origine.

| Chemin | Droit obtenu |
|--------|--------------|
| Création de l'objet | tous |
| Droit direct, ou par un groupe dont on est membre | celui qui est donné |
| Dossier qui contient l'objet | au plus l'édition (D-70) |
| Deck qui contient la carte | le droit sur le deck, sans la propriété ni la création de la carte |
| Deck public, si l'on est connecté | lecture |
| Lien de lecture ouvert par cette session | lecture, tant que le lien est valable |

Le droit effectif est le plus haut. L'état du deck s'applique ensuite : suppression différée, lecture et copie seulement ; suppression immédiate, rien.

Règles d'application :
- Chaque service commence par demander le droit. Il n'y a pas de route sans droit déclaré : un test parcourt le contrat et échoue s'il en trouve une.
- Un objet qu'on ne peut pas lire répond **404**, comme s'il n'existait pas. Un objet lisible dont l'action est refusée répond **403**.
- Le suivi de classe (D-108) a son propre modèle de réponse, sans champ pour les notes : elles ne peuvent pas en sortir par oubli. L'évolution semaine par semaine (D-139) est calculée par l'API à partir de `review_log`, depuis l'entrée de l'élève dans le groupe ; seuls les totaux sortent.
- Une liste passe par la même fonction qu'un objet seul : il n'y a pas de seconde version des règles écrite en SQL.

## 5. Flux délicats

### Réviser

`domain/review` s'appuie sur la bibliothèque `fsrs` 6.3 (MIT, D-128), réglée ainsi (vérifié) : pas d'étapes d'apprentissage, car notre intervalle quotidien en tient lieu ; pas de hasard, pour que l'intervalle annoncé sous une note soit celui qui s'applique.

| Notion | Règle |
|--------|-------|
| Jour | Le même pour tous : il commence à 2 h UTC (défaut, D-136), soit 3 h en France l'hiver et 4 h l'été. L'app n'a pas à connaître le fuseau de la personne |
| Intervalle global | FSRS, en jours entiers, comptés de journée en journée et non par blocs de 24 heures. Après l'arrondi, « bien » et « facile » dépassent toujours d'au moins un jour l'intervalle précédent, et « difficile », « bien », « facile » tombent des jours différents (CA-05). N'avance qu'à la première note du jour d'une carte nouvelle ou à échéance (D-58) |
| Intervalle quotidien | « À revoir » : 10 minutes (défaut). Les autres notes : terminé pour aujourd'hui. S'il ne reste que ces cartes, elles reviennent sans attendre |
| Fragile | Dernière note « à revoir », ou probabilité de s'en souvenir sous 70 % (défaut). Exemple : une carte notée « bien » une seule fois devient fragile après 22 jours sans révision |
| Ordre du jour | De la plus faible probabilité de s'en souvenir à la plus forte (D-93) |

**Examen.** Un plan recalculé chaque jour, qui ne modifie jamais la progression :
1. les cartes nouvelles sont réparties également sur les jours restants (108 cartes en 12 jours : 9 par jour) ;
2. une carte connue passe à son échéance si elle tombe avant la date ;
3. une carte dont l'échéance tombe après la date passe une fois dans les 3 derniers jours (défaut), la moins sûre le plus près de l'examen ;
4. un jour manqué se répartit sur les suivants.

Comme le plan est à part, les cartes reprennent leur rythme normal après la date sans rien défaire.

### Réviser quand le réseau coupe (D-101)

```mermaid
sequenceDiagram
  participant N as Navigateur
  participant A as API
  N->>A: ouvrir une session
  A-->>N: cartes, états, 4 intervalles possibles par carte
  Note over N: note donnée : identifiant unique + heure,<br/>gardée sur l'appareil (localStorage)
  N--xA: envoi impossible
  Note over N: « 3 notes en attente »
  N->>A: envoi des notes, au retour du réseau
  A-->>N: reçue, déjà reçue, ou refusée avec un code
```

- L'identifiant, avec la personne, est la clé de `review_log` : une note renvoyée ne compte qu'une fois, et personne n'apprend quels identifiants les autres ont utilisés.
- Le navigateur envoie l'âge de la note, en secondes, et non son heure : l'horloge d'un téléphone peut être fausse. L'API refait le calcul au moment où la note a été donnée.
- Sans réponse au bout de 8 secondes, le réseau est considéré comme coupé. Les notes repartent dans l'ordre : au retour du réseau, au chargement d'une page, sinon toutes les 15 secondes.
- Sans réseau, l'app n'annonce pas quand une carte ratée reviendra : seule l'API le calcule.
- Note écartée, et la personne en est informée : accès perdu entre-temps, carte changée de sens depuis, ou note trop ancienne (défaut : 30 jours).
- « Annuler la dernière note » rétablit l'état d'avant, gardé dans `review_log`.

### Importer

1. Le fichier arrive, sa taille est contrôlée pendant la réception.
2. `domain/imports` le lit et rend des cartes, des refus et, pour un CSV, les réglages du deck lus dans ses en-têtes ([format-import.md](format-import.md)). Le fichier est supprimé aussitôt.
3. Les cartes lues forment un brouillon (`import_drafts`), effacé après 24 h (défaut). L'aperçu se fait dessus.
4. La personne choisit la destination et confirme. Les cartes sont créées tout de suite, en une transaction : 2 000 cartes prennent moins d'une seconde à l'essai, sur un serveur local.
5. Le rapport reste attaché à l'import.

Le fichier n'est donc jamais conservé, avec ou sans compte. Le site vérifie sa taille avant l'envoi, pour donner la limite réelle. Un deck Anki dépasse souvent 4 Mo à cause de ses images et de ses sons, que l'app ignore : le message propose de le réexporter sans « Inclure les médias ».

Un fichier est hostile par principe :
- Anki : seule la base de la collection est extraite, dans un fichier temporaire, avec une taille décompressée limitée, puis ouverte en lecture seule. Son HTML est converti en Markdown par la bibliothèque standard : seules quelques marques passent, le reste disparaît.
- Texte : UTF-8, sinon encodage reconnu par `charset-normalizer`, sinon refus.

L'export `.apkg` s'écrit avec la bibliothèque standard, dans l'ancien format (D-91). À vérifier en réimportant le fichier dans Anki.

### Transmettre, supprimer un compte

Les délais ne reposent sur aucun minuteur : chaque ligne porte sa date limite, et le passage quotidien traite celles qui sont dépassées. Un arrêt de l'app ne fait rien perdre.

```mermaid
stateDiagram-v2
  [*] --> proposée
  proposée --> acceptée : accepte
  proposée --> à_confirmer : refuse ou délai dépassé
  à_confirmer --> proposée : le créateur confirme ou choisit
  à_confirmer --> proposée : sans réponse, personne suivante
  à_confirmer --> annulée : le créateur annule
  proposée --> annulée : le créateur annule
  proposée --> épuisée : plus personne
```

À la suppression d'un compte, l'étape « à confirmer » disparaît. L'ordre de succession (D-38) est une fonction pure de `domain/succession`.

Effacer un compte vide la ligne `users` (identifiant Google, e-mail, pseudonyme, nom). Une ligne sans donnée personnelle reste tant qu'un objet attend un nouveau créateur, puis disparaît.

## 6. Échéances

Rien ne tourne en continu (D-142). Une fois par jour, Vercel appelle `/api/internal/deadlines`, protégée par `CRON_SECRET`, qui traite ce qui est dépassé, par petits lots. Elle peut être rejouée sans effet en double.

| Échéance | Effet |
|----------|-------|
| Corbeille, suppression différée | Efface le deck |
| Retour en privé différé | Coupe l'accès |
| Transmission sans réponse | Passe à l'étape suivante |
| Compte en suppression | Efface les données, ouvre les successions |
| Session sans compte inactive | Efface ses objets |
| Invitation, lien, brouillon d'import | Efface ou ferme |
| Notifications, signalements, historique des notes | Efface au-delà de la durée de conservation |

Une échéance dépassée compte tout de suite, même avant ce passage : les services comparent la date eux-mêmes. Seuls l'effacement et les notifications peuvent attendre jusqu'à 24 heures.

## 7. Sécurité

### Connexion

- **Google** par OpenID Connect (`httpx` et `joserfc`), avec PKCE, et les seules portées `openid email`. Nom et photo ne sont pas demandés (D-63). Une adresse non vérifiée par Google est refusée.
- **Première connexion** : rien n'est écrit en base avant l'âge déclaré et le pseudonyme choisi (D-89). D'ici là, l'identité tient dans un cookie chiffré de 15 minutes.
- **Session** : un identifiant aléatoire de 256 bits dans un cookie `HttpOnly`, `Secure`, `SameSite=Lax`. La base n'en garde que l'empreinte. Se déconnecter la supprime.
- **Requêtes venues d'un autre site** : toute écriture exige un en-tête `Origin` identique à l'adresse de l'app.
- **Modes** : `AUTH_MODE` vaut `google`, `mock` ou `off`. `APP_ENV` vaut `production` par défaut ; l'API refuse alors de démarrer si le mode n'est pas `google` (D-85), car n'importe qui pourrait entrer sous l'identité d'un autre. Elle refuse aussi le mode développement sur Vercel ou avec une `PUBLIC_URL` qui n'est pas sur la machine, et la production sans `CLIENT_IP_HEADER` (D-152).

### Scripts injectés (CSP)

L'app affiche du texte écrit par d'autres : c'est son principal risque. La règle devient stricte : seuls les scripts portant un code tiré au hasard à chaque page (nonce) s'exécutent (D-132).

Essai du 2026-12-20 sur une copie du site : les 14 scripts de la page portent le nonce, les thèmes marchent, et un script injecté est bloqué. **Contrepartie** : Next.js ne peut plus calculer les pages à l'avance. `cacheComponents` et `partialPrefetching` sont donc retirés. C'est acceptable : presque toutes les pages dépendent de la personne connectée. Les styles en ligne restent autorisés.

### Autres protections

| Risque | Réponse |
|--------|---------|
| Deviner un code d'invitation | 8 caractères sans ambiguïté (plus de 800 milliards de combinaisons) et nombre d'essais limité |
| Savoir si une adresse a un compte | Même réponse, même statut dans tous les cas (D-62, D-116) |
| Dépasser les places d'un lien à plusieurs en même temps | La place est prise et vérifiée dans la même instruction (vérifié avec 20 entrées simultanées) |
| Saturer l'app | Limites par session et par adresse IP, comptées en base. L'adresse n'y est jamais : seulement une empreinte, dont la clé change chaque jour, effacée au passage quotidien |
| Lire le lien d'un autre dans un journal | Les journaux ne gardent pas les jetons des liens |
| Faille dans une dépendance | `make security` sur chaque PR et chaque semaine (D-123) |

Les jetons des liens de lecture et d'invitation sont gardés en clair en base, pour que la personne qui gère puisse les recopier. Ils n'ouvrent rien de plus que ce que contient déjà cette base.

### Données personnelles (RGPD)

| Donnée | Pourquoi | Durée |
|--------|----------|-------|
| Identifiant Google, e-mail | Se connecter, recevoir un partage | Jusqu'à l'effacement du compte |
| Pseudonyme | Être reconnu des autres | Idem |
| Nom, prénom (facultatifs) | Être reconnu dans un groupe, si la personne le choisit | Idem |
| Date de la déclaration d'âge | Prouver qu'elle a été faite | Idem |
| Adresse d'une personne invitée sans compte | Activer le partage | 30 jours (défaut) |
| Progression | Réviser | Jusqu'à l'effacement, ou la remise à zéro |
| Historique des notes | Annuler, ne pas compter deux fois, montrer l'évolution, à soi et à qui enseigne au groupe (D-139) | 365 jours (défaut, D-138) |
| Signalements | Traiter et justifier | 1 an après la décision (défaut) |
| Adresse IP dans les journaux | Sécurité | 1 heure, durée des journaux de Vercel gratuit |

- Une réponse de l'API n'a jamais d'e-mail ni de nom, hors des exceptions D-64, D-66 et D-96. Un test parcourt tous les modèles de réponse.
- Les journaux n'ont ni e-mail, ni nom, ni texte de carte.
- **Essais avec des comptes de test seulement** : les offres gratuites de Vercel et de Turso n'incluent pas de contrat de traitement des données. Il le faut avant d'accueillir une vraie personne (section 8). Vercel est concerné même sans rien stocker : l'API y tourne, donc les données personnelles y passent, et ses journaux gardent des adresses IP.
- **Avant la production** : page de confidentialité, registre des traitements, avis juridique sur D-97, D-108 et D-115, et vérification des obligations DSA (D-73).

## 8. Exploitation

### Hébergement : Vercel et Turso pour commencer (D-140)

| | Vercel Hobby | Turso Free |
|---|---|---|
| Sert à | Site et API | Base de données |
| Prix | 0 € | 0 € |
| Comprend, par mois | 1 million d'appels, 4 heures de calcul, 100 Go de trafic | 5 Go, 500 millions de lignes lues, 10 millions écrites |
| Si c'est dépassé | Mise en pause, jusqu'à 30 jours | Requêtes bloquées (à vérifier) |
| Sauvegarde | Retour à la version précédente | Retour en arrière sur 24 heures |
| Limite d'usage | Personnel ou non commercial | Aucune trouvée |
| Contrat de traitement des données | Offres payantes seulement | Offres payantes seulement (dès 4,99 $ par mois) |

Turso a été racheté par Supabase en octobre 2026. Les deux entreprises sont américaines, donc soumises au CLOUD Act, même avec des données en Irlande.

**Avant d'ouvrir à de vrais élèves**, deux chemins, sans changer le code :
- passer aux offres payantes de Vercel et de Turso, qui incluent ce contrat ;
- ou louer un serveur en France, environ 5 € HT par mois : mêmes conteneurs qu'en local, base dans un fichier. C'est le moins cher, et l'entreprise est européenne.

### Serveur : étude des prix

Prix relevés le 2026-12-20 sur les sites officiels, hors taxes et par mois. Besoin mesuré au repos : API 69 Mo, site 198 Mo, base 34 Mo ; la base n'a plus de conteneur. 4 Go de mémoire laissent donc une large marge.

| Offre | Contenu | Calcul | Total HT |
|-------|---------|--------|----------|
| **OVHcloud VPS-1** (recommandé) | 2 cœurs, 4 Go, 40 Go | 3,81 € + sauvegarde quotidienne 1,10 € | **4,91 €** (5,89 € TTC) |
| OVHcloud VPS-2 | 4 cœurs, 8 Go, 75 Go | 7,21 € + 1,10 € | 8,31 € |
| Scaleway DEV1-S | 2 cœurs, 2 Go, 20 Go | 6,55 € + IPv4 3,65 € + disque 1,90 € | 12,10 € |
| Scaleway DEV1-M | 3 cœurs, 4 Go, 40 Go | 14,74 € + 3,65 € + 3,80 € | 22,19 € |
| Scaleway DEV1-S + base gérée DB-DEV-S | Idem, base à part | 12,10 € + 11,39 € + disque de la base | plus de 23,49 € |
| Hetzner CX23 | 2 cœurs, 4 Go, 40 Go | environ 5,49 €, selon des comparateurs | non confirmé |

- Les prix OVHcloud sont affichés « à partir de ». Un comparateur indique 4,49 € pour le VPS-1 sans engagement, au lieu de 3,81 € sur 12 mois : à confirmer au moment de commander.
- Hetzner : son site n'affichait pas ses prix et marquait ses offres « not available » le jour du relevé.
- Coûts Scaleway calculés sur 730 heures.

#### Autres offres gratuites étudiées

| Offre | Pourquoi elle n'est pas retenue |
|-------|---------------------------------|
| Oracle Cloud (2 cœurs Arm, 12 Go) | Un serveur à administrer. Offre divisée par deux en juin 2026, sans annonce selon [InfoQ](https://www.infoq.com/news/2026/07/oracle-cloud-free-tier-limits/) ; serveur inactif parfois repris |
| Render | Mise en veille après 15 minutes, base effacée au bout de 30 jours |
| Neon (PostgreSQL, 1 Go) | Solution de repli si Turso pose problème : il faudrait revoir les requêtes propres à SQLite |
| Supabase (PostgreSQL, 500 Mo) | Mise en pause après une semaine sans activité |

À ajouter : un nom de domaine (prix non étudié). Google ne facture pas la connexion à notre connaissance ; à confirmer. L'app n'envoie aucun e-mail, donc pas de service d'envoi.

### Sauvegardes

- **Pendant les essais** : le retour en arrière de Turso, sur 24 heures. Suffisant pour des comptes de test.
- **Avant d'ouvrir à de vrais élèves** : une copie chiffrée chaque nuit chez un autre hébergeur, par exemple Scaleway Object Storage (0,00803 € par Go et par mois), gardée 30 jours, avec une clé gardée ailleurs et une restauration essayée.
- **Un compte effacé ne revient pas par une sauvegarde** : le délai d'annulation d'un compte doit être au moins égal à la conservation des sauvegardes. La demande de suppression est alors toujours dans la sauvegarde restaurée, et le passage quotidien la rejoue. L'app refuse de démarrer si ces deux valeurs se contredisent.

### Mise en production

1. Une PR de `dev` vers `main`, relue et fusionnée sur GitHub.
2. Vercel construit et met en ligne la branche `main`, après les contrôles de la CI.
3. La base est mise à jour avant la mise en ligne.
4. Vérifier la version affichée (D-122). Sur Vercel, elle vient du commit construit (à vérifier en phase 8).

**Revenir en arrière** (D-145) :
- une migration qui échoue est annulée en entier, et la mise en ligne s'arrête ;
- si la nouvelle version pose problème, on remet la précédente en un clic. La base reste telle quelle : une migration est compatible avec la version juste avant. On ajoute, on met en ligne, on retire plus tard ;
- défaire une migration (`make rollback TO=0004`) efface les données qu'elle a ajoutées. À lancer à la main, avec la version qui contient cette migration, avant de remettre l'ancienne ;
- à étudier en phase 8 : remettre seul la version précédente quand la nouvelle ne répond pas.

Les versions d'essai des autres branches utilisent une base à part, jamais celle de production.

Les secrets sont saisis à la main dans Vercel, jamais dans le dépôt.

### Surveillance

Journaux en JSON sur la sortie standard. `GET /api/health` vérifie la base et ses migrations. Une sonde externe appelle cette route et prévient. Pas de service de métriques en première version.

## 9. Valeurs par défaut

Chacune est une variable d'environnement, documentée dans `.env.example` (D-134).

| Variable | Défaut | Sert à |
|----------|--------|--------|
| `DECK_TRASH_DAYS` | 30 | Suppression différée et corbeille (D-56) |
| `DECK_PRIVATE_GRACE_DAYS` | 30 | Retour en privé différé (D-72) |
| `TRANSFER_ACCEPT_DAYS` | 30 | Accepter une transmission (D-67) |
| `TRANSFER_CREATOR_REPLY_DAYS` | 7 | Réponse du créateur avant de proposer à la personne suivante (D-67) |
| `ACCOUNT_DELETION_DAYS` | 30 | Annuler la suppression d'un compte (D-80) |
| `INVITATION_DAYS` | 30 | Invitation et droit en attente (D-64) |
| `INVITE_LINK_DAYS`, `INVITE_LINK_USES` | 14, 40 | Valeurs proposées pour un lien de groupe (D-95) |
| `READING_LINK_DAYS`, `READING_LINK_USES` | 30, 40 | Valeurs proposées pour un lien de lecture (D-97) |
| `MEMBER_LIST_MAX` | 200 | Personnes invitées en une liste (D-88) |
| `ANONYMOUS_ENABLED` | `true` | Usage sans compte et liens de lecture (D-45, D-119) |
| `GUEST_INACTIVITY_DAYS`, `GUEST_WARNING_DAYS` | 30, 7 | Effacer une session inactive, prévenir avant (D-77) |
| `GUEST_MAX_CARDS` | 500 | Cartes sans compte, alerte à 90 % (D-77) |
| `IMPORT_MAX_MB` | 4 | Taille d'un fichier ; pas plus sur Vercel (D-142) |
| `IMPORT_MAX_UNPACKED_MB` | 200 | Collection Anki décompressée (D-91) |
| `IMPORT_MAX_SECONDS` | 10 | Lecture d'une collection Anki : au-delà, elle est refusée (#26) |
| `IMPORT_MAX_CARDS` | 10000 | Cartes par import |
| `IMPORT_DRAFT_HOURS` | 24 | Brouillon d'import |
| `NOTIFICATION_DAYS` | 180 | Historique des notifications (D-118) |
| `REPORT_DAYS` | 365 | Signalement après sa décision (D-73) |
| `REVIEW_LOG_DAYS` | 365 | Historique des notes (D-138) |
| `OFFLINE_RATING_MAX_DAYS` | 30 | Note renvoyée après une coupure |
| `CARD_UNDO_SECONDS` | 10 | Annuler la suppression d'une carte (D-100) |
| `CARD_FIELD_MAX_CHARS` | 10000 | Longueur d'une face |
| `DECK_NAME_MAX_CHARS` | 100 | Longueur du nom d'un deck |
| `CATALOG_SAMPLE_CARDS` | 5 | Cartes d'exemple (D-71) |
| `PUBLIC_TAGS_MAX`, `PUBLIC_TAG_MAX_CHARS` | 5, 30 | Étiquettes publiques (D-111) |
| `NEW_CARDS_PER_SESSION` | 20 | Proposition de départ, réglable par chacun (D-93) |
| `DAY_START_HOUR_UTC` | 2 | Début du jour, en UTC (D-136) |
| `AGAIN_MINUTES` | 10 | Retour d'une carte « à revoir » |
| `FSRS_RETENTION` | 0.9 | Part de cartes dont on veut se souvenir |
| `FRAGILE_BELOW` | 0.7 | Seuil de « fragile » |
| `EXAM_FINAL_DAYS` | 3 | Derniers jours d'un examen |
| `EXAM_MAX_DAYS` | 730 | Date d'examen la plus lointaine |
| `SESSION_DAYS` | 30 | Session sans visite |
| `RATE_LIMIT_SESSION`, `RATE_LIMIT_ADDRESS` | 300, 3000 | Écritures par minute, par navigateur et par adresse (D-134) |
| `CLIENT_IP_HEADER` | vide ; obligatoire en production | En-tête où le proxy écrit l'adresse du visiteur ; sur Vercel, `x-vercel-forwarded-for` (D-152) |
| `VERCEL` | vide | Mis à 1 par Vercel, jamais à la main : le mode développement est alors refusé (D-152) |
| `PSEUDONYM_MAX_CHARS` | 30 | Longueur d'un pseudonyme |
| `MIN_AGE`, `MIN_AGE_LAW`, `MIN_AGE_LAW_URL` | 15, article 45, son lien | Âge minimum (D-89, D-90) |
| `BACKUP_DAYS` | 1 | Conservation des sauvegardes ; 1 jour chez Turso gratuit |

Trois réglages doivent rester cohérents ; l'app refuse de démarrer sinon : `ACCOUNT_DELETION_DAYS` ≥ `BACKUP_DAYS`, `REVIEW_LOG_DAYS` ≥ `OFFLINE_RATING_MAX_DAYS`, et `DAY_START_HOUR_UTC` entre 0 et 23. Changer l'heure de début ne recalcule pas les journées passées.

Sans valeur par défaut, car elles dépendent de l'instance : `PUBLIC_URL`, `DATABASE_URL`, `DATABASE_AUTH_TOKEN` (avec Turso), `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `SESSION_SECRET`, `CRON_SECRET`, `ADMIN_GOOGLE_IDS`. En local, Docker Compose leur donne une valeur de test.

## 10. Tests

| Niveau | Porte sur | Outil | Commande |
|--------|-----------|-------|----------|
| Règles | `domain`, sans base | `pytest`, et `hypothesis` pour les droits et FSRS | `make check` |
| Services et routes | Vraie base : un fichier SQLite par test, et le serveur de Turso en CI | `pytest` | `make check` |
| Site | Fonctions pures | `node --test` | `make check` |
| Stack | Conteneurs, en-têtes, version | `pytest` | `make test-stack` |
| Parcours | Chaque critère CA-xx | Playwright et `axe` (accessibilité) | `make test-e2e`, skill `e2e` |

Propriétés vérifiées sur des cas tirés au hasard :
- personne ne donne plus que son propre droit ;
- ajouter un chemin ne baisse jamais un droit ; en retirer un ne l'augmente jamais ;
- un objet a toujours exactement un créateur ;
- la même note envoyée deux fois donne le même état qu'une fois.

Trois tests gardent l'ensemble : pas de route sans droit déclaré, pas de donnée personnelle dans une réponse, pas d'import interdit entre les parties du code.

## 11. Ce qui change dans le dépôt

À faire en phase 4, avant le premier lot :
1. ajouter `migrate` et le volume de la base à `docker-compose.yml` et relayer `/api` (fait) ;
2. créer les dossiers de la section 2 et le contrôle `import-linter` (fait ; les notes hors réseau sont dans `lib/review/outbox.ts`) ;
3. passer à la CSP à nonce et retirer `cacheComponents` et `partialPrefetching` (fait) ;
4. mettre en place `next-intl` et les types générés (fait) ;
5. écrire `config.py` et son refus de démarrer en production (fait) ;
6. préciser les dossiers dans `.claude/rules/` (fait).

## 12. Questions ouvertes

Aucune.
