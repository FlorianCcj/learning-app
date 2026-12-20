# TAD · Learning App

Comment l'app est construite. Ce qu'elle doit faire est dans [INTENT.md](../INTENT.md) ; le pourquoi de chaque choix, dans [DECISIONS.md](../DECISIONS.md) (D-xx). En cas d'écart, l'intention l'emporte.

| Version | Date | Changement |
|---------|------|------------|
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
  N[Navigateur] -->|HTTPS| E[entry<br/>Caddy]
  E -->|/api/*| A[api<br/>FastAPI]
  E -->|le reste| W[web<br/>Next.js]
  W -->|contrat OpenAPI| A
  A --> D[(db<br/>PostgreSQL 18)]
  J[worker<br/>même image que l'API] --> D
  A -.->|connexion| G[Google ou mock]
```

| Service | Rôle | Image |
|---------|------|-------|
| `entry` | Une seule adresse pour tout, HTTPS en production, envoie `/api` à l'API et le reste au site | `caddy:2` |
| `web` | Affiche les écrans. Ne connaît que le contrat de l'API | `learning-app-web` |
| `api` | Vérifie les droits, applique les règles, seule à écrire en base avec `worker` | `learning-app-api` |
| `worker` | Ce qui se fait plus tard : gros imports, exports, échéances | `learning-app-api`, autre commande |
| `migrate` | Met la base à jour, puis s'arrête. `api` et `worker` l'attendent | `learning-app-api`, autre commande |
| `db` | Toutes les données | `postgres:18` |

La même stack tourne en local, en CI et en production ; seules les variables changent.

**Pourquoi un service d'entrée.** Une seule origine évite d'ouvrir l'API à d'autres sites (pas de CORS) et garde la session dans un cookie. Faire relayer `/api` par Next.js aurait suffi pour les petites requêtes, mais pas pour les fichiers : un envoi de 50 Mo arrive **tronqué à 10 Mo, sans erreur** (vérifié, limite `proxyClientMaxBodySize` de Next.js). L'entrée envoie donc `/api` directement à l'API. Avec `pnpm dev`, sans Docker, Next.js relaie `/api` : cette limite y reste.

**Pas de stockage de fichiers** en première version (D-125). Un fichier importé est lu, puis supprimé ; un export est gardé en base jusqu'à son expiration. Garage et l'API S3 (D-27) arriveront avec les images et les sons (P-3).

## 2. Découpage du code

### API

```
api/
  src/learning_app_api/
    main.py       assemble l'app
    config.py     lit les variables d'environnement, refuse de démarrer si elles sont dangereuses
    domain/       règles pures : review/, access/, cards/, imports/, succession/
    services/     cas d'usage : une transaction, les droits, les règles, la base
    store/        tables SQLAlchemy et requêtes
    routes/       routes FastAPI, modèles d'entrée et de réponse
    auth/         Google, mock, sessions
    jobs/         boucle du worker, échéances
  migrations/     Alembic
  tests/          même découpage que src/
```

| Partie | Peut importer | N'importe jamais |
|--------|---------------|------------------|
| `domain` | rien d'autre que Python, `fsrs`, `markdown-it-py`, `nh3` | FastAPI, SQLAlchemy, `services`, `store`, `routes` |
| `store` | `domain` | `services`, `routes` |
| `services` | `domain`, `store` | `routes`, FastAPI |
| `routes`, `jobs`, `auth` | `services`, `domain` | `store` directement |

`import-linter` vérifie ce tableau dans `make check-api`. L'accès à la base est synchrone (SQLAlchemy 2, `psycopg` 3) : plus simple à lire et à tester, et FastAPI exécute ces routes dans des threads.

### Site

```
web/
  app/            routes et écrans
  components/ui/  boutons, champs, cartes : le design system
  lib/api/        client généré depuis le contrat, jamais modifié à la main
  lib/offline/    notes en attente de réseau
  messages/       fr.json, en.json
  proxy.ts        en-tête CSP et son nonce
```

- **Premier affichage** par le serveur Next.js, qui appelle l'API avec le cookie de la personne. Ensuite, le navigateur appelle `/api`.
- **Textes** par `next-intl`, sans langue dans l'URL : le choix enregistré, sinon la langue du navigateur (D-87). Un test échoue si une clé manque dans une langue.
- **Markdown** affiché par `react-markdown`, qui n'exécute pas le HTML contenu dans une carte.
- **PWA** : un manifeste et des icônes, sans *service worker* en première version. À vérifier sur iOS et Android au lot concerné (CA-99).

### Contrat entre les deux

L'API écrit `openapi.json` ; `openapi-typescript` en tire les types, `openapi-fetch` fait les appels. Les deux fichiers générés sont versionnés, et `make check` échoue s'ils ne sont pas à jour (D-131).

## 3. Données

Identifiants : UUID version 7 (`uuidv7()`, natif en PostgreSQL 18, vérifié). Dates en UTC. Les contraintes importantes sont dans la base (unicité, clés étrangères), pas seulement dans le code.

| Domaine | Tables | À retenir |
|---------|--------|-----------|
| Personnes | `users`, `sessions` | Une session sans compte est une ligne `users` de type `guest`, sans profil. Elle crée et révise avec le même code qu'un compte |
| Contenu | `decks`, `cards`, `card_editors`, `review_items` | `creator_id` sur chaque objet, toujours rempli. Une carte donne une ou plusieurs `review_items` (recto, verso, un par trou) : c'est elles qu'on révise |
| Révision | `progress`, `review_log`, `card_suspensions`, `review_sources`, `review_exclusions`, `exams`, `exam_targets` | `progress` a une ligne par personne et par carte à réviser. Pas de ligne : carte nouvelle. Remettre à zéro : supprimer la ligne |
| Droits | `grants` | Un sujet (personne ou groupe), un droit, un objet (deck, carte ou label), qui l'a donné et quand |
| Labels | `labels`, `label_items`, `memberships`, `moderators`, `class_tracking` | `labels.kind` vaut `objects` ou `people`, et ne change jamais. Un label d'objets est un dossier dès qu'un droit est donné dessus ; ce n'est pas stocké, donc jamais faux |
| Invitations | `invitations`, `invite_links`, `join_requests`, `reading_links`, `reading_link_uses` | `reading_link_uses` est unique par lien et par session : revenir ne compte pas deux fois (D-119) |
| Transmission | `transfers` | Au plus une en cours par objet |
| Catalogue | `public_tags`, `reports`, `report_messages`, `appeals` | L'étiquette publique est unique par deck, sur une clé sans majuscules, accents ni espaces en trop (D-111) |
| Messages | `notifications`, `notification_settings`, `card_error_reports` | Un type et des paramètres, jamais une phrase : le site traduit (D-86) |
| Travaux | `jobs`, `import_drafts`, `exports` | Voir les sections 5 et 6 |

**Recherche** (catalogue, cartes d'un deck, étiquettes publiques) : extensions `unaccent` et `pg_trgm` de PostgreSQL, sans moteur de recherche à part. Elle ignore les majuscules et les accents.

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
| Intervalle global | FSRS, en jours entiers. N'avance qu'à la première note du jour d'une carte nouvelle ou à échéance (D-58) |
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
  Note over N: note donnée : identifiant unique + heure,<br/>gardée sur l'appareil (IndexedDB)
  N--xA: envoi impossible
  Note over N: « 3 notes en attente »
  N->>A: envoi des notes, au retour du réseau
  A-->>N: reçue, déjà reçue, ou refusée avec un code
```

- L'identifiant est la clé de `review_log` : une note renvoyée ne compte qu'une fois.
- L'API refait le calcul avec l'heure de la note, bornée entre l'ouverture de la session et maintenant.
- Note écartée, et la personne en est informée : accès perdu entre-temps, carte changée de sens depuis, ou note trop ancienne (défaut : 30 jours).
- « Annuler la dernière note » rétablit l'état d'avant, gardé dans `review_log`.

### Importer

1. Le fichier arrive, sa taille est contrôlée pendant la réception.
2. `domain/imports` le lit et rend des cartes et des refus. Le fichier est supprimé aussitôt.
3. Les cartes lues forment un brouillon (`import_drafts`), effacé après 24 h (défaut). L'aperçu se fait dessus.
4. La personne choisit la destination et confirme. Jusqu'à 500 cartes (défaut), la création est immédiate ; au-delà, `worker` s'en charge et prévient.
5. Le rapport reste attaché à l'import.

Le fichier n'est donc jamais conservé, avec ou sans compte.

Un fichier est hostile par principe :
- Anki : seule la base de la collection est extraite, dans un fichier temporaire, avec une taille décompressée limitée, puis ouverte en lecture seule. Son HTML est nettoyé (`nh3`), puis converti en Markdown.
- Texte : UTF-8, sinon encodage reconnu par `charset-normalizer`, sinon refus.

L'export `.apkg` s'écrit avec la bibliothèque standard, dans l'ancien format (D-91). À vérifier en réimportant le fichier dans Anki.

### Transmettre, supprimer un compte

Les délais ne reposent sur aucun minuteur : chaque ligne porte sa date limite, et `worker` traite celles qui sont dépassées. Un arrêt de l'app ne fait rien perdre.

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

## 6. Travaux en arrière-plan

`worker` lit la table `jobs` toutes les 5 secondes (`FOR UPDATE SKIP LOCKED`) et passe les échéances toutes les 10 minutes (défauts). Chaque travail peut être rejoué sans effet en double. Pas de file de messages à exploiter (D-129).

| Échéance | Effet |
|----------|-------|
| Corbeille, suppression différée | Efface le deck |
| Retour en privé différé | Coupe l'accès |
| Transmission sans réponse | Passe à l'étape suivante |
| Compte en suppression | Efface les données, ouvre les successions |
| Session sans compte inactive | Efface ses objets |
| Invitation, lien, brouillon d'import, export | Efface ou ferme |
| Notifications, signalements, historique des notes | Efface au-delà de la durée de conservation |

Une échéance dépassée compte tout de suite, même si `worker` ne l'a pas encore traitée : les services comparent la date eux-mêmes.

## 7. Sécurité

### Connexion

- **Google** par OpenID Connect (`authlib`), avec PKCE, et les seules portées `openid email`. Nom et photo ne sont pas demandés (D-63). Une adresse non vérifiée par Google est refusée.
- **Première connexion** : rien n'est écrit en base avant l'âge déclaré et le pseudonyme choisi (D-89). D'ici là, l'identité tient dans un cookie chiffré de 15 minutes.
- **Session** : un identifiant aléatoire de 256 bits dans un cookie `HttpOnly`, `Secure`, `SameSite=Lax`. La base n'en garde que l'empreinte. Se déconnecter la supprime.
- **Requêtes venues d'un autre site** : toute écriture exige un en-tête `Origin` identique à l'adresse de l'app.
- **Modes** : `AUTH_MODE` vaut `google`, `mock` ou `off`. `APP_ENV` vaut `production` par défaut ; l'API refuse alors de démarrer si le mode n'est pas `google` (D-85).

### Scripts injectés (CSP)

L'app affiche du texte écrit par d'autres : c'est son principal risque. La règle devient stricte : seuls les scripts portant un code tiré au hasard à chaque page (nonce) s'exécutent (D-132).

Essai du 2026-12-20 sur une copie du site : les 14 scripts de la page portent le nonce, les thèmes marchent, et un script injecté est bloqué. **Contrepartie** : Next.js ne peut plus calculer les pages à l'avance. `cacheComponents` et `partialPrefetching` sont donc retirés. C'est acceptable : presque toutes les pages dépendent de la personne connectée. Les styles en ligne restent autorisés.

### Autres protections

| Risque | Réponse |
|--------|---------|
| Deviner un code d'invitation | 8 caractères sans ambiguïté (plus de 800 milliards de combinaisons) et nombre d'essais limité |
| Savoir si une adresse a un compte | Même réponse, même statut dans tous les cas (D-62, D-116) |
| Dépasser les places d'un lien à plusieurs en même temps | Le lien est verrouillé en base pendant l'entrée |
| Saturer l'app | Limites par session et par adresse IP, en mémoire, sans rien enregistrer |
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
| Adresse IP dans les journaux | Sécurité | 14 jours (défaut) |

- Une réponse de l'API n'a jamais d'e-mail ni de nom, hors des exceptions D-64, D-66 et D-96. Un test parcourt tous les modèles de réponse.
- Les journaux n'ont ni e-mail, ni nom, ni texte de carte.
- **Avant la production** : page de confidentialité, registre des traitements, avis juridique sur D-97, D-108 et D-115, et vérification des obligations DSA (D-73).

## 8. Exploitation

### Hébergement : étude des prix

Prix relevés le 2026-12-20 sur les sites officiels, hors taxes et par mois. Besoin mesuré au repos : API 69 Mo, site 198 Mo, base 34 Mo ; avec `worker` et l'entrée, environ 500 Mo estimés. 4 Go de mémoire laissent donc une large marge.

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

#### Offres gratuites

| Offre | Ce qui est gratuit | Pourquoi elle convient ou non |
|-------|--------------------|-------------------------------|
| **Oracle Cloud Always Free** | 2 cœurs Arm et 12 Go de mémoire, 200 Go de disque, 20 Go de stockage d'objets, sans limite de durée | **La seule qui fait tourner toute la stack.** Régions dans l'UE : Paris, Marseille, Francfort… |
| Render | Services de 512 Mo, une base | Mise en veille après 15 minutes, réveil d'environ une minute. Base effacée au bout de 30 jours. Déconseillé par Render pour la production |
| Vercel (Hobby) | Site et API en conteneurs, encore en bêta | Faisable en adaptant l'app, voir plus bas |
| Turso | Base de 5 Go | Base SQLite, pas PostgreSQL : il faudrait revenir sur D-126. Racheté par Supabase en octobre 2026 |
| Supabase | Base PostgreSQL de 500 Mo | Mise en pause après une semaine sans activité |
| Neon | Base de 1 Go, 100 heures de calcul par mois | Base seulement : `worker`, qui la consulte sans arrêt, épuiserait ces heures |

Vercel, avec une base Neon à Francfort, est la seconde possibilité. Elle demanderait trois changements :
- les imports seraient limités à 4,5 Mo, au lieu de 50 ;
- `worker` ne pourrait pas tourner en continu : avec 1 Go, il épuise les 420 Go-heures du mois en 17 jours. Il faudrait le remplacer par un appel planifié, au mieux toutes les 15 minutes ;
- l'offre gratuite est réservée à un usage personnel ou non commercial.

La production sur un serveur aurait alors une autre forme que les essais. C'est pourquoi Oracle reste recommandé. Vercel, Neon, Turso et Supabase sont aussi des entreprises américaines.

Ce qu'il faut savoir d'Oracle :
- L'offre a été divisée par deux en juin 2026, sans annonce selon [InfoQ](https://www.infoq.com/news/2026/07/oracle-cloud-free-tier-limits/). Elle peut encore changer.
- Un serveur jugé inactif peut être **repris par Oracle** : moins de 20 % de processeur, de réseau et de mémoire pendant 7 jours. Avec 12 Go, l'app n'en utiliserait que 4 %. Réserver 1 cœur et 2 Go garderait la mémoire au-dessus du seuil, d'après notre estimation de 500 Mo.
- La création peut échouer faute de place dans la région.
- L'entreprise est américaine, donc soumise au CLOUD Act, même avec des données à Paris.
- Le processeur est Arm : la CI devra construire les images pour `arm64` et `amd64`.

#### Choix proposé, en deux temps (D-135)

1. **Pour essayer, gratuit** : Oracle Cloud, en région de l'UE, avec des comptes de test ou quelques proches prévenus.
2. **Avant d'ouvrir à de vrais élèves, environ 5 € HT par mois** : OVHcloud VPS-1, en France.

Passer de l'un à l'autre, c'est restaurer une sauvegarde et changer l'adresse : la stack est la même. Rien n'est à louer avant la phase 8 ; d'ici là, tout tourne en local.

OVHcloud est le moins cher des payants, l'entreprise est européenne, et on passe au VPS-2 sans migration. La base gérée de Scaleway éviterait les sauvegardes à faire soi-même, mais coûte environ cinq fois plus : à reconsidérer si l'app a de vrais utilisateurs.

À ajouter : un nom de domaine (prix non étudié). Google ne facture pas la connexion à notre connaissance ; à confirmer. L'app n'envoie aucun e-mail, donc pas de service d'envoi.

### Sauvegardes

- Chaque nuit : `pg_dump`, chiffré avec `age`, envoyé sur **Scaleway Object Storage** (une zone, 0,00803 € par Go et par mois) : 6 Go coûtent 5 centimes. Un autre hébergeur, car les sauvegardes du VPS restent dans le même centre de données que lui.
- La clé de déchiffrement n'est pas sur le serveur.
- Conservation : 30 jours (défaut). Perte maximale : 24 heures.
- Une restauration est essayée avant l'ouverture, puis tous les trois mois.
- **Un compte effacé ne revient pas par une sauvegarde** : le délai d'annulation d'un compte doit être au moins égal à la conservation des sauvegardes. La demande de suppression est alors toujours dans la sauvegarde restaurée, et `worker` la rejoue. L'app refuse de démarrer si ces deux valeurs se contredisent.

### Mise en production

1. Une PR de `dev` vers `main`, puis un tag `vX.Y.Z`.
2. La CI construit les images, les contrôle et les publie sur le registre de GitHub.
3. Sur le serveur : récupérer les images, lancer `migrate`, redémarrer. Rien ne se construit sur le serveur.
4. Vérifier la version affichée (D-122).

Revenir en arrière, c'est relancer l'image précédente. Une migration reste donc compatible avec la version d'avant : on ajoute, on déploie, on retire plus tard.

Les secrets sont dans un fichier `.env` sur le serveur, écrit à la main, jamais dans le dépôt ni dans la CI.

### Surveillance

Journaux en JSON sur la sortie standard. `GET /health` vérifie la base. Une sonde externe appelle cette route et prévient. Pas de service de métriques en première version.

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
| `IMPORT_MAX_MB` | 50 | Taille d'un fichier (D-74) |
| `IMPORT_MAX_UNPACKED_MB` | 200 | Collection Anki décompressée (D-91) |
| `IMPORT_MAX_CARDS` | 10000 | Cartes par import |
| `IMPORT_BACKGROUND_CARDS` | 500 | Au-delà, en arrière-plan |
| `IMPORT_DRAFT_HOURS` | 24 | Brouillon d'import |
| `EXPORT_DAYS` | 7 | Fichier d'export disponible (D-75) |
| `NOTIFICATION_DAYS` | 180 | Historique des notifications (D-118) |
| `REPORT_DAYS` | 365 | Signalement après sa décision (D-73) |
| `REVIEW_LOG_DAYS` | 365 | Historique des notes (D-138) |
| `OFFLINE_RATING_MAX_DAYS` | 30 | Note renvoyée après une coupure |
| `CARD_UNDO_SECONDS` | 10 | Annuler la suppression d'une carte (D-100) |
| `CARD_FIELD_MAX_CHARS` | 10000 | Longueur d'une face |
| `CATALOG_SAMPLE_CARDS` | 5 | Cartes d'exemple (D-71) |
| `PUBLIC_TAGS_MAX`, `PUBLIC_TAG_MAX_CHARS` | 5, 30 | Étiquettes publiques (D-111) |
| `NEW_CARDS_PER_SESSION` | 20 | Proposition de départ, réglable par chacun (D-93) |
| `DAY_START_HOUR_UTC` | 2 | Début du jour, en UTC (D-136) |
| `AGAIN_MINUTES` | 10 | Retour d'une carte « à revoir » |
| `FSRS_RETENTION` | 0.9 | Part de cartes dont on veut se souvenir |
| `FRAGILE_BELOW` | 0.7 | Seuil de « fragile » |
| `EXAM_FINAL_DAYS` | 3 | Derniers jours d'un examen |
| `SESSION_DAYS` | 30 | Session sans visite |
| `MIN_AGE`, `MIN_AGE_LAW`, `MIN_AGE_LAW_URL` | 15, article 45, son lien | Âge minimum (D-89, D-90) |
| `BACKUP_DAYS` | 30 | Conservation des sauvegardes |

Trois réglages doivent rester cohérents ; l'app refuse de démarrer sinon : `ACCOUNT_DELETION_DAYS` ≥ `BACKUP_DAYS`, `REVIEW_LOG_DAYS` ≥ `OFFLINE_RATING_MAX_DAYS`, et `DAY_START_HOUR_UTC` entre 0 et 23. Changer l'heure de début ne recalcule pas les journées passées.

Sans valeur par défaut, car elles dépendent de l'instance : `PUBLIC_URL`, `DATABASE_URL`, `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `SESSION_SECRET`, `ADMIN_GOOGLE_IDS`. En local, Docker Compose leur donne une valeur de test.

## 10. Tests

| Niveau | Porte sur | Outil | Commande |
|--------|-----------|-------|----------|
| Règles | `domain`, sans base | `pytest`, et `hypothesis` pour les droits et FSRS | `make check` |
| Services et routes | Vraie base PostgreSQL | `pytest` | `make check`, avec Docker pour la base |
| Site | Fonctions pures | `node --test` | `make check` |
| Stack | Conteneurs, en-têtes, version | `pytest` | `make test-stack` |
| Parcours | Chaque critère CA-xx | Playwright et `axe` (accessibilité) | skill `e2e` |

Propriétés vérifiées sur des cas tirés au hasard :
- personne ne donne plus que son propre droit ;
- ajouter un chemin ne baisse jamais un droit ; en retirer un ne l'augmente jamais ;
- un objet a toujours exactement un créateur ;
- la même note envoyée deux fois donne le même état qu'une fois.

Trois tests gardent l'ensemble : pas de route sans droit déclaré, pas de donnée personnelle dans une réponse, pas d'import interdit entre les parties du code.

## 11. Ce qui change dans le dépôt

À faire en phase 4, avant le premier lot :
1. ajouter `entry`, `db`, `migrate` et `worker` à `docker-compose.yml` ;
2. créer les dossiers de la section 2 et le contrôle `import-linter` ;
3. passer à la CSP à nonce et retirer `cacheComponents` et `partialPrefetching` ;
4. mettre en place `next-intl` et les types générés ;
5. écrire `config.py` et son refus de démarrer en production ;
6. préciser les dossiers dans `.claude/rules/`.

## 12. Questions ouvertes

Aucune question technique. Une décision reste à valider avant la phase 8 : l'hébergement (D-135).
