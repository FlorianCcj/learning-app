---
validated: yes
---
# Plan — Story s46-password-sign-in

Branch: `feature/s46-password-sign-in`
Research: `docs/research/s46-password-sign-in.md` — à lire d'abord ; ce plan ne la répète pas.
Design : `docs/designs/s46-password-sign-in/design.md`, validé. Les chemins `api/…` courts partent de `api/src/learning_app_api/`.

## Target story

S'inscrire avec un pseudonyme, une adresse et un mot de passe, garder ses decks, se reconnecter ailleurs, sans réglage Google. Critères AC1 à AC12 : `docs/stories.md`, s46. Décisions : D-159, D-160 (l'avertissement), D-163.

## Décisions du plan

| Sujet | Choix | Pourquoi |
|---|---|---|
| Mode | `AUTH_MODE=password`, nouveau défaut | Démarrer en production sans rien régler (AC1) |
| Production | Seul `password` est accepté : « AUTH_MODE must be password in production » | D-159. `google` reste possible en développement |
| Où proposer le mot de passe | Modes `password` et `mock`. Ailleurs, les deux routes répondent 404 | Essayer les deux sur la même stack |
| Ce que le site sait | `Instance` gagne `password_sign_in`, `google_sign_in`, `password_min_chars`, `min_age`, `min_age_law`, `min_age_law_url` | Le site ne devine rien |
| Routes | `POST /api/auth/sign-in` et `POST /api/auth/sign-up`, règle `Visitor`. La page à retrouver est dans la demande et passe par `safe_destination` | Pas de cookie intermédiaire : rien n'est gardé avant la création |
| Empreinte | Argon2id de `cryptography`, 19 Mio, 2 passes, 1 voie, format PHC, dans `services/passwords.py` | ADR 164. Aucun nouveau paquet |
| Texte du mot de passe | Mis en forme NFC, rien d'autre. 16 caractères au moins (`PASSWORD_MIN_CHARS`), 128 au plus, en dur | Un « é » tapé sur deux appareils doit rester le même. Le calcul, lui, est borné par la taille du texte reçu : 1024 caractères, vérifiés avant la mise en forme. Régler ces deux tailles n'aiderait personne |
| Base | `users.password_hash`, vide par défaut, migration `0027` | La version précédente l'ignore (D-145) |
| Adresse vérifiée | `google_id` rempli. Pas de colonne | Le mock et Google le remplissent, le mot de passe non |
| Adresse unique | Vérifiée dans la transaction qui écrit, contre **tous** les comptes, à l'inscription comme dans `create_account` (Google et son mock). Pas de contrainte en base | D-159. Des doublons peuvent exister ; `BEGIN IMMEDIATE` suffit |
| Google change l'adresse d'un compte pour une adresse déjà prise | La connexion marche, l'ancienne adresse reste | Refuser fermerait la porte à une personne qui n'y peut rien |
| Compter les essais | Table `request_counts`, clé = empreinte de l'identifiant nettoyé, sans date ni minute | Tient 15 minutes et passe minuit ; `forget_requests` nettoie déjà |
| Fin du blocage | 15 minutes après le dernier essai **compté**. Un essai refusé pendant le blocage n'est pas compté | Le délai affiché est vrai, et insister ne prolonge pas le blocage |
| Réglages | `SIGN_IN_ATTEMPTS=5`, `SIGN_IN_WAIT_MINUTES=15` (1440 au plus : le ménage passe après un jour) | |
| Ordre des refus | Âge, pseudonyme, adresse, mot de passe mal formés ; puis pseudonyme pris, adresse prise | Le calcul de l'empreinte se fait hors de la transaction d'écriture, donc avant de savoir ce qui est pris |
| Codes | `sign_in_wrong` (422), `sign_in_blocked` (429, `limit` = minutes restantes), `email_invalid`, `email_taken`, `password_too_short`, `password_too_long` | `fieldOf` relie les quatre derniers à leur champ |
| Taille des textes reçus (ajouté après la revue) | Identifiant et adresse : 254 ; mot de passe : 1024 ; page à retrouver : 2000 ; tout nom, étiquettes comprises : 200, plafond aussi des quatre réglages de longueur d'un nom (une seule constante, `NAME_MAX_CHARS`, dans `config.py`). Au-delà : `invalid_request`, que le site traduit, y compris dans la page du catalogue | Même règle que `NewAccess.to`. Un nom un peu trop long garde sa réponse, avec sa limite |
| Note que l'API juge mal formée (ajouté après la seconde revue) | Laissée de côté et comptée, comme tout autre refus de la note. Son âge est plafonné à 366 jours, ce que l'API accepte | Gardée, elle bloquerait les suivantes. Le plafond donne la vraie réponse, `rating_too_old`, tant que `OFFLINE_RATING_MAX_DAYS` ne dépasse pas 365 (30 par défaut) |
| Attendre (ajouté après la revue) | `Retry-After`, en secondes, sur les 429 des deux routes | Comme la limite qui existe déjà |
| Adresse IP | `SIGN_IN_RATE_LIMIT_ADDRESS=300` par minute, connexions et inscriptions ensemble. Empreinte de l'adresse par `_key`, qui change chaque jour ; refus `too_many_requests` | Demandé par la story (D-134). Une école entière partage une adresse : 300 la laisse passer, 3000 calculs d'empreinte occuperaient le serveur. Valeur proposée |

## Tasks (ordered)

1. [x] **Tests d'acceptation.** Écrire les onze tests du tableau, avec des squelettes sans logique. Les voir échouer sur leur assertion, les faire relire, les commiter seuls : `test(s46-password-sign-in): acceptance tests`.
2. [x] **Réglages.** `config.py` : mode et défaut, refus en production, quatre réglages nouveaux (`password_min_chars`, `sign_in_attempts`, `sign_in_wait_minutes`, `sign_in_rate_limit_address`). `.env.example`, `docker-compose.yml`. Adapter `test_config.py` (`PRODUCTION`, défaut) et `test_contract.py:85`. → AC2
3. [x] **Base.** Colonne `password_hash`, migration `0027` relue, `make_tombstone` la vide. `make_tombstone` et `test_migrate.py` passent. → AC11
4. [x] **Mot de passe et identifiant.** `domain/accounts.py` : `sign_in_key(text)` (adresse nettoyée si c'en est une, sinon `pseudonym_key`) et `clean_password(text, min_chars)`. `services/passwords.py` : `hash_password`, et `matches(password, stored | None)`, qui fait le même calcul quand il n'y a pas d'empreinte. → AC4, AC7, AC9
5. [x] **Compteurs.** `store/limits.py` : lire, ajouter un (repart à un après le délai), oublier. `services/limits.py` : `count_sign_in` et `forget_sign_in`. `TooManyRequests` accepte un code et un `limit`, sans changer ses appels actuels. Limite par adresse IP, en réutilisant `_key` ; `auth/limits.py` rend publique la lecture de l'adresse. → AC8
6. [x] **Cas d'usage.** `services/accounts.py` : `sign_up` et `sign_in_with_password`, qui finissent par `_enter`. `store/accounts.py` : `add_account` accepte un compte sans identité Google ; recherche d'un compte **avec empreinte** par pseudonyme ou adresse ; adresse déjà prise. La règle vaut aussi dans `create_account` et `sign_in`, dont la signature ne bouge pas. → AC3 à AC6
7. [x] **Adresse non vérifiée.** `invitations_to` et `find_by_email` exigent un `google_id`. `verified_email(user)` remplace `me.email` dans les appels à `waiting_for` et `delete_answered` : quatre dans `services/groups.py`, un dans `services/notifications.py`. `sign_up` n'appelle pas `tell_waiting_shares`. → AC10
8. [x] **Routes et contrat.** Les deux routes, les champs d'`Instance`, `/start` qui mène à `/sign-in` en mode `password`. Le mot de passe est un `SecretStr`. `test_contract.py` : ajouter `password` et `password_hash` aux champs surveillés, et déclarer ceux des deux demandes. `make contract`. → AC1, AC7, AC9
9. [x] **Site.** `/sign-in` refait, `/sign-in/new` créé, `SignInLink` mène à `/sign-in?next=…`, textes et codes dans les deux langues, `aboutEmail` corrigé aussi pour « Moi », `ProfileFields` découpé pour ne reprendre que le pseudonyme. Composants existants seulement. `UI check` : les treize cas de la maquette, dans les six thèmes, à 375 et 320 px, plus lint et types. → AC12
10. [x] **Navigateur, stack et documents.** Un scénario neuf, `e2e/tests/password.spec.ts`. Adapter `sign-in.spec.ts`, `sharing.spec.ts` et `test_stack.py:68` au nouveau texte. `docs/deployment.md` perd l'étape « Le client Google » et les variables `GOOGLE_*`. `docs/prd.md` gagne la ligne « Se connecter sans Google » et reprend CA-42 et CA-61. Mettre à jour `docs/architecture.md`, `AGENTS.local.md` (ligne « Auth ») et les notes inexactes de s46 dans `docs/stories.md` (voir la recherche).

Dix tâches et 25 tests, dont quatre ajoutés après la revue : dans les limites que la story fixe avant de découper, mais dans le haut. Si l'exécution déborde, la coupe est AC8 seul (tâche 5), dans une story s54 à livrer **avant** toute mise en ligne.

## Run interdicts

- Ne pas toucher `auth/google.py`, `/callback`, `/mock`, `/pending`, `/account` (levé après la revue pour la seule taille des textes reçus) ni `web/app/sign-in/welcome/` : leur diff reste vide. Dans `web/app/sign-in/mock/`, rien ne change non plus.
- Ne pas changer la signature de `create_account` ni les aides `join`, `account` et `signIn` des tests.
- Aucun nouveau paquet, côté API comme côté site.
- Aucune valeur de mot de passe dans un journal, une erreur, une adresse de page ou une réponse.
- Rien de s47 à s53 : ni codes de secours, ni questions, ni changement de mot de passe, ni administrateurs. `ADMIN_GOOGLE_IDS` ne bouge pas.
- Ne lire ni copier aucun `.env` ; seul `.env.example` se modifie.
- Ne pas modifier un test d'acceptation gelé. Un test qui semble faux arrête le travail.

## The point everything turns on

**Un essai doit être compté avant la vérification du mot de passe, dans sa propre transaction.** À comparer avec `store/engine.py:37` : un refus levé dans une transaction efface ce qu'elle a écrit.

L'ordre dans `sign_in_with_password` :
1. transaction d'écriture : si l'identifiant est bloqué, refuser ; sinon, compter ;
2. transaction de lecture : chercher le compte ;
3. hors transaction : `matches`, toujours exécuté ;
4. transaction d'écriture : oublier les essais et entrer.

Trois endroits où ce plan peut se tromper :
- **Un accès par adresse oublié** (tâche 7). Comparer avec `grep -rnE "Invitation\.email|User\.email|me\.email" api/src`. Les deux `me.email` qui comparent une saisie à sa propre adresse (`sharing.py:122`, `groups.py:315`) restent : ils n'ouvrent rien.
- **Une réponse qui diffère** entre compte inconnu, compte Google sans mot de passe et mauvais mot de passe : code, statut, corps, en-têtes et calcul effectué.
- **Un verrou tenu pendant le calcul** : `hash_password` et `matches` ne sont jamais appelés dans `database.write()`.

Risque accepté : une personne peut bloquer l'identifiant d'une autre, et le blocage peut être renouvelé. L'autre identifiant, pseudonyme ou adresse, permet d'entrer s'il n'est pas bloqué lui aussi : chacun se bloque séparément. Le message conseille à tous de l'essayer. Les sessions déjà ouvertes ne sont pas touchées. Les codes de secours de s48 marcheront aussi pendant un blocage (D-160).

## Files touched

- API : `config.py`, `domain/accounts.py`, `services/{accounts,passwords,limits,context,groups,notifications}.py`, `store/{accounts,access,limits,account_deletions,tables}.py`, `store/migrations/versions/0027_*.py`, `routes/{auth,instance}.py`
- Correction après la revue : `routes/{texts,errors,labels,decks,cards,groups,exams,me,imports,catalog}.py`, `web/lib/review/outbox.ts`, `AGENTS.md` (par `install.sh`)
- Correction après la seconde revue : `config.py`, `routes/texts.py`, `web/lib/review/{outbox,ratings}.ts`, `web/app/catalog/{page,catalog-filters}.tsx`, `web/app/decks/data.ts`, `docs/architecture.md`
- Site : `web/app/sign-in/page.tsx` et son formulaire, `web/app/sign-in/new/`, `web/components/account/{sign-in-link,profile-fields}.tsx`, `web/lib/api/{refusal.ts,openapi.json,schema.ts}`, `web/messages/{fr,en}.json`
- Tests : les fichiers du tableau, `api/tests/{test_config,test_contract}.py`, `e2e/tests/{password,sign-in,sharing}.spec.ts`, `tests/stack/test_stack.py`
- Configuration et documents : `.env.example`, `docker-compose.yml`, `docs/{deployment,architecture,prd,stories}.md`, `AGENTS.local.md`, `docs/decisions/164-empreinte-du-mot-de-passe.md` et `docs/decisions/README.md`

## Acceptance tests

Les tests de service passent par une vraie base SQLite, comme tous ceux du projet : la transaction fait partie de ce qui est vérifié.

| Criterion | Test (file › name) | Layer |
|---|---|---|
| AC1 | `api/tests/routes/test_password_routes.py` › `test_ac1_production_starts_without_google_and_offers_a_password` | route |
| AC2 | `api/tests/test_password_mode.py` › `test_ac2_production_refuses_any_other_mode_and_says_why` | réglages |
| AC3 | `api/tests/services/test_passwords.py` › `test_ac3_signing_up_keeps_the_decks_and_the_progress` | service |
| AC4 | `api/tests/services/test_passwords.py` › `test_ac4_a_sign_up_with_something_missing_keeps_nothing` | service |
| AC5 | `api/tests/services/test_passwords.py` › `test_ac5_a_pseudonym_or_an_address_is_used_once_whatever_the_capitals` | service |
| AC6 | `api/tests/services/test_passwords.py` › `test_ac6_the_pseudonym_or_the_address_opens_the_same_account` | service |
| AC7 | `api/tests/routes/test_password_routes.py` › `test_ac7_an_unknown_account_and_a_wrong_password_get_the_same_answer` | route |
| AC8 | `api/tests/services/test_passwords.py` › `test_ac8_too_many_attempts_block_the_typed_identifier_for_a_while` | service |
| AC9 | `api/tests/routes/test_password_routes.py` › `test_ac9_the_password_is_nowhere_and_its_fingerprint_only_in_the_database` | route |
| AC10 | `api/tests/services/test_passwords.py` › `test_ac10_an_unverified_address_receives_nothing` | service |
| AC11 | `api/tests/services/test_passwords.py` › `test_ac11_an_account_being_deleted_can_only_cancel_then_leaves_nothing` | service |
| AC12 | `UI check` : `/sign-in/new`, l'avertissement est visible avant le bouton, dans les deux langues | écran |

Ce que quatre d'entre eux doivent contenir pour ne pas être creux :
- **AC7** compare statut, corps et en-têtes de trois cas (inconnu, compte du faux Google, mauvais mot de passe) et vérifie que le calcul a eu lieu dans les trois.
- **AC8** commence à 23 h 55, utilise cinq écritures du même pseudonyme (`nina_bio`, `@Nina_Bio`, `NÍNA_bio`…), puis le bon mot de passe. Il vérifie aussi un compte inconnu, l'adresse du même compte, qui n'est pas bloquée, et la fin du délai.
- **AC9** lit toutes les colonnes de toutes les tables, les réponses d'inscription, de connexion, de `/me` et de l'export, et les journaux, y compris après une demande mal formée.
- **AC10** crée un partage de deck **et** une invitation de groupe avant l'inscription, puis un partage après. Un compte du faux Google avec une adresse invitée reçoit bien les siens.

## Test strategy

Quatorze tests de plus, soit **25 sur 25**. Les deux qui parlent d'une adresse non vérifiée viennent de la relecture des tests d'acceptation ; les quatre marqués « revue », de la correction de F1, F2 et F5. Les fichiers de ces tests sont gelés : ceux-ci vont dans `services/test_sign_in_rules.py` et `routes/test_password_door.py`.

| Règle | Fichier |
|---|---|
| Un essai est compté même si la vérification échoue en route, et quand plusieurs arrivent ensemble | `services/test_sign_in_rules.py` |
| Une connexion réussie remet le compte à zéro | `services/test_sign_in_rules.py` |
| Un mot de passe trop long est refusé à l'inscription | `services/test_sign_in_rules.py` |
| Trop de connexions depuis une adresse IP sont refusées, et l'adresse n'est pas écrite en clair | `routes/test_password_door.py` |
| Avec Google aussi, une adresse déjà prise est refusée à la création, et un changement d'adresse ne prend pas celle d'une autre personne | `services/test_sign_in_rules.py` |
| Les deux routes répondent 404 en mode `google` et `off` | `routes/test_password_door.py` |
| La page à retrouver ne mène jamais à un autre site | `routes/test_password_door.py` |
| Avec une adresse non vérifiée, entrer dans un groupe d'une autre façon n'efface pas l'invitation envoyée à cette adresse | `services/test_sign_in_rules.py` |
| Avec une adresse non vérifiée, une notification ne mène pas au groupe où seule l'adresse est invitée | `services/test_sign_in_rules.py` |
| Revue : chaque texte envoyé aux deux routes a une taille maximale, la même pour un compte connu ou non ; en dessous, chaque règle garde sa réponse | `routes/test_password_door.py` |
| Revue : un refus 429 dit combien de secondes attendre, à un compte inconnu aussi | `routes/test_password_door.py` |
| Revue : un mot de passe bien trop long est refusé sans être lu, même sans passer par les routes | `services/test_sign_in_rules.py` |
| Revue : un nom reçu, étiquettes comprises, a une taille maximale ; un peu trop long, il garde sa réponse | `routes/test_labels.py` |
| Seconde revue, dans deux tests qui existaient, sans fonction de plus : une note mal formée ne bloque pas les suivantes, et son âge ne dépasse pas celui du contrat ; un réglage de nom au-dessus de 200 empêche de démarrer | `web/lib/review/outbox.test.ts`, `test_config.py` |
| Dans un navigateur : créer un deck sans compte, s'inscrire, puis se connecter avec son adresse dans un autre navigateur et rouvrir le deck | `e2e/tests/password.spec.ts` |

- **Une fois, à la fin de l'exécution** : `make check`. `make test-turso`, car la base change. `make test-stack`, car la configuration change.
- **Au ship** : `make test-e2e` sur `password`, `sign-in` et `sharing`. La CI lance tout.
- **À surveiller** : aucun test de partage ni de groupe existant ne doit changer, sauf s'il donne la même adresse à deux comptes : l'exécution le signale. S'il en casse un, la tâche 7 est fausse.
- **Non vérifié ici** : Argon2id sur Vercel. La stack Docker le vérifie dans l'image ; Vercel, à la première mise en ligne.

## Definition of Done

- Les douze critères tenus, les onze tests gelés non modifiés.
- `make check`, `make test-turso` et `make test-stack` verts, inscrits dans `docs/verif/s46-password-sign-in.md`.
- Écrans regardés dans les six thèmes et comparés à la maquette.
- La PR dit : migration `0027` et retour en arrière (D-145), nouveau défaut d'`AUTH_MODE`, risque de blocage accepté.
- Revue passée, avec un contrôle de sécurité avant la fusion : cette story ouvre la porte de l'app.
- Fusion dans `dev` par une personne. Pas de mise en ligne avec cette story.
