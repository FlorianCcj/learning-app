# Architecture — Learning App

> Comment l'app est construite. Ce qu'elle doit faire est dans [prd.md](prd.md), qui l'emporte en cas d'écart ; la mise en ligne est dans [deployment.md](deployment.md). Dans le code et les décisions, « TAD, section N » désigne la section N de ce document. L'historique jusqu'à la version 0.40 est dans `assets/archives/docs/specs/tad.md`.

## Starting point
Existing codebase, mapped and conformed to.

## Stack

| Partie | Choix | Décision |
|---|---|---|
| Site | Next.js 16, React, Tailwind 4, `next-intl` | D-48, D-86, D-132 |
| API | Python 3.14, FastAPI, contrat OpenAPI | D-131 |
| Base | SQLite en local, Turso (libSQL) en ligne ; SQLAlchemy 2, Alembic | D-141, D-144 |
| Répétition espacée | FSRS | D-12 |
| Connexion | Mot de passe ; un faux Google hors production | D-45, D-85, D-159 |
| Hébergement | Vercel et Turso, en Irlande | D-140, D-143 |

## Où trouver quoi

| Rubrique zero-to-prod | Section |
|---|---|
| Repo structure, patterns | 1 et 2, puis « Project conventions » de `AGENTS.local.md` et `.claude/rules/` |
| Data model | 3 |
| Integration points, droits | 4 et 7 |
| Flux | 5 et 6 |
| Target environment | 1 et 8, puis [deployment.md](deployment.md) |
| Réglages, tests | 9 et 10 |
| Design / UX | [design-system.md](design-system.md), `docs/storyboards.html` |

Trois marques reviennent dans ce document :
- **vérifié** : essayé ou lu à la source le 2026-12-20 ;
- **à vérifier** : choix retenu, pas encore essayé, avec le moment où l'essayer ;
- **défaut** : valeur de configuration, modifiable sans toucher au code (section 9).

## 1. Vue d'ensemble

```mermaid
flowchart LR
  N[Navigateur] -->|/api| A[api<br/>FastAPI]
  N -->|le reste| W[web<br/>Next.js]
  W -->|contrat OpenAPI| A
  A --> D[(SQLite<br/>fichier ou Turso)]
  A -.->|connexion| G[Google ou mock, hors production]
  P[Passage quotidien] -.-> A
```

| Partie | En local et en CI | Sur Vercel |
|--------|-------------------|------------|
| `web` | Conteneur `learning-app-web` | Service Next.js |
| `api` | Conteneur `learning-app-api` | Service Python, en Irlande (`dub1`) |
| Base | Fichier SQLite dans un volume Docker | Turso, en Irlande (`aws-eu-west-1`) |
| Migrations | Conteneur `migrate`, lancé avant l'API | Avant la mise en ligne (à vérifier au premier déploiement) |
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
| Personnes | `users`, `sessions`, `recovery_codes`, `administrators`, `used_install_codes` | Une session sans compte est une ligne `users` de type `guest`, sans profil. Elle crée et révise avec le même code qu'un compte. `recovery_codes` a une ligne par compte : toute la série, chiffrée ensemble (D-165). `administrators` n'a que l'identifiant du compte ; `used_install_codes`, l'empreinte d'un code et sa date d'usage, sans lien vers une personne (D-166) |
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
2. `domain/imports` le lit et rend des cartes, des refus et, pour un CSV, les réglages du deck lus dans ses en-têtes ([format-import.md](specs/format-import.md)). Le fichier est supprimé aussitôt.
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

Tant que le créateur peut annuler la suppression de son compte, sa demande est gelée : ni acceptation, ni passage à la personne suivante, et le temps restant est gardé (D-157, pas encore codé : s35). Une fois le compte effacé, l'étape « à confirmer » disparaît. L'ordre de succession (D-38) est une fonction pure de `domain/succession`.

Effacer un compte vide la ligne `users` (identifiant Google, e-mail, empreinte du mot de passe, pseudonyme, nom) et supprime ses codes de secours et son rôle d'administrateur. Une ligne sans donnée personnelle reste tant qu'un objet attend un nouveau créateur, puis disparaît.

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

- **Mot de passe** (D-159) : on se connecte avec son pseudonyme ou son adresse. La base ne garde qu'une empreinte Argon2id (D-164), calculée hors de toute transaction. Un compte inconnu, un compte sans mot de passe et un mauvais mot de passe donnent la même réponse, après le même calcul.
- **Essais ratés** : comptés par identifiant saisi, une fois nettoyé, et avant de vérifier le mot de passe. Au-delà de la limite, cet identifiant attend, même avec le bon mot de passe. Un tiers peut donc bloquer cet identifiant, et le blocage peut être renouvelé. La personne peut entrer avec son autre identifiant, pseudonyme ou adresse, s'il n'est pas bloqué lui aussi : chacun se bloque séparément. Le message conseille de l'essayer, dans les mêmes termes pour tous. Ses sessions déjà ouvertes restent (risque accepté, s46). Un code de secours marche aussi pendant un blocage, et ne le lève pas (D-160). Le refus dit le délai, en minutes à l'écran et en secondes dans `Retry-After`.
- **Changer son mot de passe** (D-160) : il faut retaper l'actuel. Le nouveau est posé, toutes les sessions du compte sont fermées et une neuve est ouverte pour l'appareil utilisé, avec un cookie neuf, dans une seule transaction. Elle relit d'abord l'empreinte vérifiée : si le mot de passe a changé entre-temps, c'est refusé. L'appareil utilisé change aussi de session, car qui connaît le mot de passe a peut-être aussi la session.
- **Retaper son mot de passe** : une seule fonction, `confirm_password` (`services/accounts.py`), avec `confirmed_account` au moment d'écrire. Ses essais sont comptés par personne, à part de la connexion, avec les mêmes réglages : un tiers qui bloque la connexion n'empêche pas de changer de mot de passe, et changer ne lève pas ce blocage. Une personne qui tient une session ouverte du compte peut, elle, bloquer le changement, et recommencer (risque accepté, s47).
- **Codes de secours** (D-160, D-165) : donnés à l'inscription, relus ou renouvelés en retapant son mot de passe. Un code ouvre le compte avec un nouveau mot de passe. Toute la série est remplacée quand un code sert, quand le mot de passe change ou à la demande. Ils sont chiffrés avec une clé par compte, tirée de `SESSION_SECRET` : changer ce secret les rend illisibles, et l'app le dit à qui veut les revoir. Le code est vérifié et remplacé dans une seule transaction, après le calcul de l'empreinte : envoyé deux fois au même instant, il ne sert qu'une fois. Tous les refus sont les mêmes, après le même calcul et le même nombre de requêtes. Ses essais sont comptés par adresse IP, à part de la connexion, et jamais par compte : un tiers bloquerait la personne. Qui trouve un code et connaît le pseudonyme prend le compte sans délai (risque accepté, D-160). Les réponses qui portent des codes interdisent le cache.
- **Administrateurs** (D-161, D-162, D-166) : le rôle est une ligne de `administrators`, relue à chaque demande par une seule fonction, `is_admin` (`services/administrators.py`). Il suit le compte, pas le pseudonyme. Le premier s'obtient en saisissant `INSTALL_CODE` à l'adresse `/me/administrator`, vers laquelle l'app ne mène pas. Le code est vérifié, marqué comme utilisé et échangé contre le rôle dans une seule transaction : il ne sert qu'une fois, même envoyé par deux personnes au même instant. L'empreinte des codes utilisés est un SHA-256 sans clé, pour que changer `SESSION_SECRET` ne les fasse pas oublier. Un code faux, déjà utilisé ou absent de la configuration donne la même réponse. Les essais sont comptés par compte, à part, avec les réglages de la connexion. Qui tient une session ouverte du compte peut le bloquer, qui crée plusieurs comptes a cinq essais avec chacun, et qui vole le code avant son usage devient administrateur (risques acceptés, s49). Un administrateur traite aussi les signalements de ses propres decks (D-162). Pour les autres créateurs, le seul contrôle est `is_admin`. `deck_creator_id` et `former_creator_ids` restent écrites pour la version précédente (D-145), mais plus aucune règle ne les lit. Il est donc juge de ses decks, sans trace de sa décision (risque accepté, s52).
- **Adresse e-mail** : elle ne sert qu'à un compte. L'app n'envoie pas d'e-mail, donc une adresse tapée à l'inscription n'est pas vérifiée : elle n'ouvre ni partage, ni invitation, ni notification (D-163). Seule compte l'adresse d'un compte qui a un identifiant Google (`verified_email`). On ne partage et on n'invite avec une adresse que si `share_by_address` est vrai. L'API le tire de `AUTH_MODE` (`google` ou `mock`) et le dit au site. Sinon, un partage est refusé par `share_needs_pseudonym`, après les droits et avant toute lecture d'une personne ; dans une liste, l'adresse est une ligne non reconnue. Les invitations par adresse déjà en base restent annulables et s'effacent seules : à leur date pour un partage, `INVITATION_DAYS` jours plus tard pour un groupe.
- **Google**, hors production pour l'instant, par OpenID Connect (`httpx` et `joserfc`), avec PKCE, et les seules portées `openid email`. Nom et photo ne sont pas demandés (D-63). Une adresse non vérifiée par Google est refusée.
- **Première connexion avec Google** : rien n'est écrit en base avant l'âge déclaré et le pseudonyme choisi (D-89). D'ici là, l'identité tient dans un cookie chiffré de 15 minutes.
- **Session** : un identifiant aléatoire de 256 bits dans un cookie `HttpOnly`, `Secure`, `SameSite=Lax`. La base n'en garde que l'empreinte. Se déconnecter la supprime ; changer son mot de passe, avec ou sans code de secours, les supprime toutes.
- **Requêtes venues d'un autre site** : toute écriture exige un en-tête `Origin` identique à l'adresse de l'app.
- **Modes** : `AUTH_MODE` vaut `password` par défaut, ou `google`, `mock` (le faux Google, et le mot de passe aussi) ou `off`. `APP_ENV` vaut `production` par défaut ; l'API refuse alors de démarrer si le mode n'est pas `password` (D-85, D-159). Avec `mock` ou `off`, n'importe qui pourrait entrer sous l'identité d'un autre. Elle refuse aussi le mode développement sur Vercel ou avec une `PUBLIC_URL` qui n'est pas sur la machine, et la production sans `CLIENT_IP_HEADER` (D-152).

### Scripts injectés (CSP)

L'app affiche du texte écrit par d'autres : c'est son principal risque. La règle devient stricte : seuls les scripts portant un code tiré au hasard à chaque page (nonce) s'exécutent (D-132).

Essai du 2026-12-20 sur une copie du site : les 14 scripts de la page portent le nonce, les thèmes marchent, et un script injecté est bloqué. **Contrepartie** : Next.js ne peut plus calculer les pages à l'avance. `cacheComponents` et `partialPrefetching` sont donc retirés. C'est acceptable : presque toutes les pages dépendent de la personne connectée. Les styles en ligne restent autorisés.

### Autres protections

| Risque | Réponse |
|--------|---------|
| Deviner un code d'invitation | 8 caractères sans ambiguïté (plus de 800 milliards de combinaisons) et nombre d'essais limité |
| Savoir si une adresse a un compte | Même réponse, même statut dans tous les cas (D-62, D-116), à la connexion aussi. Sans Google, partager avec une adresse est refusé avant de la chercher (D-163). Seule l'inscription dit qu'une adresse est prise (D-159) |
| Deviner un mot de passe | 16 caractères au moins, essais limités par identifiant saisi, ou par personne quand elle est connectée ; connexions, inscriptions, changements de mot de passe et demandes de codes de secours limités par adresse IP |
| Deviner un code de secours | 16 caractères, environ 79 bits, et essais limités par adresse IP |
| Deviner le code d'installation | 32 caractères au moins en production, tiré au hasard, et essais limités par compte |
| Dépasser les places d'un lien à plusieurs en même temps | La place est prise et vérifiée dans la même instruction (vérifié avec 20 entrées simultanées) |
| Saturer l'app | Un nom reçu, et chaque texte envoyé pour se connecter, s'inscrire, changer son mot de passe ou se servir d'un code de secours ou d'installation, a une taille maximale, vérifiée par le modèle de la route avant toute lecture : `routes/texts.py`, `routes/auth.py` et `routes/administrators.py`. Le texte d'une carte est vérifié par son service, contre son propre réglage (`CARD_FIELD_MAX_CHARS`). Limites par session et par adresse IP, comptées en base. L'adresse n'y est jamais : seulement une empreinte, dont la clé change chaque jour, effacée au passage quotidien. Le compte des essais ratés garde, lui, une empreinte de l'identifiant, ou de la personne, qui ne change pas avec le jour : il doit passer minuit |
| Lire le lien d'un autre dans un journal | Les journaux ne gardent pas les jetons des liens |
| Faille dans une dépendance | `make security` sur chaque PR et chaque semaine (D-123) |

Les jetons des liens de lecture et d'invitation sont gardés en clair en base, pour que la personne qui gère puisse les recopier. Ils n'ouvrent rien de plus que ce que contient déjà cette base.

### Données personnelles (RGPD)

| Donnée | Pourquoi | Durée |
|--------|----------|-------|
| Identifiant Google, e-mail | Se connecter ; avec Google seulement, recevoir un partage | Jusqu'à l'effacement du compte |
| Empreinte du mot de passe | Se connecter | Idem |
| Codes de secours, chiffrés | Retrouver son compte sans mot de passe | Idem, ou jusqu'à la série suivante |
| Rôle d'administrateur | Traiter les signalements | Idem |
| Pseudonyme | Être reconnu des autres | Idem |
| Nom, prénom (facultatifs) | Être reconnu dans un groupe, si la personne le choisit | Idem |
| Date de la déclaration d'âge | Prouver qu'elle a été faite | Idem |
| Adresse d'une personne invitée sans compte, avec Google seulement | Activer le partage | 30 jours (défaut) |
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
4. Vérifier la version affichée (D-122). Sur Vercel, elle vient du commit construit (à vérifier au premier déploiement).

**Revenir en arrière** (D-145) :
- une migration qui échoue est annulée en entier, et la mise en ligne s'arrête ;
- si la nouvelle version pose problème, on remet la précédente en un clic. La base reste telle quelle : une migration est compatible avec la version juste avant. On ajoute, on met en ligne, on retire plus tard ;
- défaire une migration (`make rollback TO=0004`) efface les données qu'elle a ajoutées. À lancer à la main, avec la version qui contient cette migration, avant de remettre l'ancienne ;
- à étudier au premier déploiement : remettre seul la version précédente quand la nouvelle ne répond pas.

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
| `PASSWORD_MIN_CHARS` | 16 | Longueur minimale d'un mot de passe, de 8 à 128 (D-159) |
| `SIGN_IN_ATTEMPTS`, `SIGN_IN_WAIT_MINUTES` | 5, 15 | Essais ratés de suite pour un identifiant, puis attente en minutes, 1440 au plus (D-159). Les mêmes, comptés à part, pour une personne connectée qui retape son mot de passe, et pour le code d'installation |
| `SIGN_IN_RATE_LIMIT_ADDRESS` | 300 | Connexions, inscriptions, changements de mot de passe et demandes de codes de secours par minute et par adresse IP |
| `RECOVERY_CODES` | 8 | Codes de secours donnés à la fois, de 2 à 20. Ne change pas les séries déjà données (D-160) |
| `RECOVERY_RATE_LIMIT_ADDRESS` | 60 | Essais d'un code de secours par minute et par adresse IP, comptés à part. Aucune mesure derrière ce chiffre |
| `CLIENT_IP_HEADER` | vide ; obligatoire en production | En-tête où le proxy écrit l'adresse du visiteur ; sur Vercel, `x-vercel-forwarded-for` (D-152) |
| `VERCEL` | vide | Mis à 1 par Vercel, jamais à la main : le mode développement est alors refusé (D-152) |
| `PSEUDONYM_MAX_CHARS` | 30 | Longueur d'un pseudonyme |
| `MIN_AGE`, `MIN_AGE_LAW`, `MIN_AGE_LAW_URL` | 15, article 45, son lien | Âge minimum (D-89, D-90) |
| `BACKUP_DAYS` | 1 | Conservation des sauvegardes ; 1 jour chez Turso gratuit |

Les réglages de longueur d'un nom (`DECK_NAME_MAX_CHARS`, `LABEL_NAME_MAX_CHARS`, `PUBLIC_TAG_MAX_CHARS`, `PSEUDONYM_MAX_CHARS`) vont jusqu'à 200, la taille maximale d'un nom reçu.

Trois réglages doivent rester cohérents ; l'app refuse de démarrer sinon : `ACCOUNT_DELETION_DAYS` ≥ `BACKUP_DAYS`, `REVIEW_LOG_DAYS` ≥ `OFFLINE_RATING_MAX_DAYS`, et `DAY_START_HOUR_UTC` entre 0 et 23. Changer l'heure de début ne recalcule pas les journées passées.

Sans valeur par défaut, car elles dépendent de l'instance : `PUBLIC_URL`, `DATABASE_URL`, `DATABASE_AUTH_TOKEN` (avec Turso), `GOOGLE_CLIENT_ID` et `GOOGLE_CLIENT_SECRET` (en mode `google`), `SESSION_SECRET`, `CRON_SECRET`, `INSTALL_CODE` (facultatif, 200 caractères au plus : sans lui, personne ne devient administrateur). En local, Docker Compose leur donne une valeur de test.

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
