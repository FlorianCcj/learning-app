---
validated: yes
---
# Plan — Story s47-change-password

Branch: `feature/s47-change-password`
Research: `docs/research/s47-change-password.md` — à lire d'abord ; ce plan ne la répète pas.
Design : `docs/designs/s47-change-password/design.md`, validé. Les chemins `api/…` courts partent de `api/src/learning_app_api/`.

## Target story

Changer son mot de passe dans son compte, et déconnecter ses autres appareils. Critères AC1 à AC6 : `docs/stories.md`, s47. Décisions : D-159, D-160.

## Décisions du plan

| Sujet | Choix | Pourquoi |
|---|---|---|
| Session de l'appareil utilisé | Toutes les sessions du compte sont fermées, puis une neuve est ouverte, avec un cookie neuf | Quelqu'un qui a le mot de passe a peut-être aussi la session. L'appareil reste connecté (AC2) |
| Route | `PUT /api/auth/password`, règle `Visitor`, réponse 204 | La porte, la limite par adresse IP, le type `Password` et le cookie sont déjà dans `routes/auth.py`. La recherche proposait `me.py` : il aurait fallu les y déplacer |
| Demande | `NewPassword` : `current_password` et `new_password`, tous deux de type `Password` | Masqués, 1024 caractères au plus. Les deux noms s'ajoutent à `SECRET_FIELDS` (`test_contract.py`) |
| Porte | `_password_door`, comme la connexion | 404 en mode `google` et `off`. Le même compteur par adresse IP : chaque appel coûte deux calculs |
| Retaper son mot de passe | `confirm_password(context, person, typed, *, now) -> str`, dans `services/accounts.py`. Rend l'empreinte vérifiée | Une seule fonction, que s48, s51 et s53 appelleront |
| Confirmer au moment d'écrire | `confirmed_account(context, session, person, fingerprint) -> User` : relit le compte, refuse si l'empreinte a changé, remet le compteur à zéro | La vérification est lente, donc hors transaction : tout peut changer entre les deux |
| Poser un mot de passe | `_set_password(session, account, fingerprint)` : nouvelle empreinte et sessions fermées | s48 et s53 y ajouteront les codes et les questions, à un seul endroit |
| Compteur | Table `request_counts`, clé = empreinte de l'identifiant de la personne, à part de la connexion | Un tiers ne peut pas la bloquer. Aucune migration |
| Réglages | Ceux de la connexion : `SIGN_IN_ATTEMPTS`, `SIGN_IN_WAIT_MINUTES` | Pas de réglage de plus. Leur commentaire le dit |
| Blocage de la connexion | Un changement ne le lève pas | Aucune décision ne le prévoit |
| Même mot de passe qu'avant | Accepté | Aucune règle ne l'interdit, et les autres appareils sont déconnectés |
| Ordre des refus | Nouveau mal formé, session sans compte, compte sans mot de passe, blocage, mot de passe actuel faux | Les trois premiers ne coûtent pas d'essai |
| Codes | `current_password_wrong` (422), `current_password_blocked` (429, `limit` = minutes, `Retry-After`), `account_without_password` (422) | `fieldOf` lie les deux premiers au bon champ. `password_wrong` irait au nouveau |
| Ce que le site sait | `Profile` et `ProfileAnswer` gagnent `has_password`. Dans `Profile`, il vaut **`True` par défaut** | Deux tests gelés de s46 comparent le profil d'un compte à mot de passe sans ce champ. En production, tout compte en a un (D-159) |
| Champs du formulaire | `current_password` et `password` | `password_too_short` va au champ nommé `password` |
| Notes en attente (changé après la revue) | `ratings.hold()` autour de l'envoi : le changement attend seulement la note déjà en route, 8 secondes au plus. Les autres sont retenues, puis partent avec la session neuve, que le changement ait réussi ou non | D'abord prévu : `ratings.retry()` avant l'envoi. Une longue file retardait le changement, ou épuisait la limite d'écritures et le faisait refuser. Un simple délai maximal aurait perdu une note partie avec l'ancienne session et arrivée après |
| Erreur sans contenu (ajouté après la revue) | `refused` juge sur le statut de la réponse | La bibliothèque rend alors une erreur vide, prise pour une réussite |

## Tasks (ordered)

1. [x] **Tests d'acceptation.** Écrire les six tests du tableau, avec des squelettes sans logique. Les voir échouer sur leur assertion, les faire relire, les commiter seuls : `test(s47-change-password): acceptance tests`.
2. [x] **Compteur.** `services/limits.py` : sortir de `count_sign_in` la partie commune (clé, code), puis ajouter `count_password_check(context, person, *, now)` et `forget_password_checks(context, session, person)`. Le comportement de la connexion ne bouge pas. → AC3, AC6
3. [x] **Sessions.** Déplacer `sign_out_everywhere` de `store/account_deletions.py` vers `store/sessions.py`, et changer son appel dans `services/account_deletion.py`. → AC2
4. [x] **Cas d'usage.** `services/accounts.py` : `confirm_password`, `confirmed_account`, `_set_password` et `change_password(context, person, *, current, new, now) -> str`, qui rend le jeton de la session neuve. `has_password` dans `Profile`. Adapter `test_accounts.py:59`, dont le compte vient de Google. → AC1, AC3, AC4, AC6
5. [x] **Route et contrat.** `PUT /auth/password` avec `set_cookie`, `has_password` dans `ProfileAnswer`, noms surveillés dans `test_contract.py`. `make contract`. → AC2, AC5
6. [x] **Champ partagé.** Déplacer `password-field.tsx` vers `web/components/account/`. Nom, libellé et texte de la case deviennent réglables, avec les valeurs actuelles par défaut. La connexion et l'inscription ne changent que d'import. `UI check` : `/sign-in` et `/sign-in/new` comme avant.
7. [x] **Écrans.** Section « Mot de passe » dans `web/app/me/profile/page.tsx`, si `has_password` et `password_sign_in`. Page et formulaire dans `web/app/me/profile/password/`, avec les deux renvois du design. Codes dans `refusal.ts`, textes du design dans les deux langues, `account_required` compris. `UI check` : tous les états du design, dans les six thèmes, à 375 et 320 px, et au clavier.
8. [x] **Navigateur et documents.** Un scénario neuf, `e2e/tests/change-password.spec.ts`. `docs/architecture.md`, section 7 : le changement, son compteur et la session neuve ; section des réglages et `.env.example` : les deux réglages servent aussi ici. `docs/stories.md` : s46 n'est plus à faire (ligne 11), et la note de s47 sur la session en cours est à corriger.

## Run interdicts

- Aucune migration, aucun nouveau paquet, aucun nouveau réglage.
- Ne pas modifier les tests gelés de s46 : `test_password_mode.py`, `test_password_routes.py`, `test_passwords.py`, `whole_database.py`. Leur diff reste vide.
- Ne pas changer ce que répond la connexion : `sign_in_with_password`, ses codes et son compteur gardent leur comportement. `test_sign_in_rules.py` et les tests existants de `test_password_door.py` restent verts sans être assouplis.
- Ne pas toucher `web/lib/review/` (levé après la revue pour une seule chose : retenir l'envoi des notes pendant le changement) : la perte des notes en attente (F14 de s46) se traite à part.
- Rien de s48 à s53 : ni codes de secours, ni questions, ni annonce à l'écran.
- `hash_password` et `matches` jamais dans `database.write()`.
- Aucun mot de passe dans un journal, une erreur, une adresse ou une réponse.
- Ne lire ni copier aucun `.env` ; seul `.env.example` se modifie.
- Ne pas modifier un test d'acceptation gelé. Un test qui semble faux arrête le travail.

## The point everything turns on

**Le nouveau mot de passe, la fermeture des sessions et l'ouverture de la neuve tiennent dans une seule transaction, qui relit d'abord l'empreinte vérifiée.**

L'ordre dans `change_password` :
1. le nouveau est bien formé (`clean_password`) ;
2. `confirm_password` : lire le compte ; compter l'essai dans sa propre transaction ; `matches`, hors transaction ;
3. `hash_password`, hors transaction ;
4. transaction d'écriture : `confirmed_account`, `_set_password`, `open_session`.

Trois endroits où ce plan peut se tromper :
- **L'essai compté trop tard.** Un refus levé dans une transaction efface ce qu'elle a écrit (`store/engine.py:38`). Comparer avec `sign_in_with_password`.
- **Trop ou trop peu de sessions fermées** : celles d'une autre personne restent, l'ancien jeton de l'appareil utilisé ne marche plus.
- **`has_password` à `True` par défaut** : un oubli dans `read_profile` proposerait le changement à un compte Google. Un test le vérifie.

Risque accepté : une personne qui tient une session ouverte du compte peut bloquer ce changement 15 minutes, en se trompant cinq fois, et recommencer.

## Files touched

- API : `services/{accounts,limits,account_deletion}.py`, `store/{sessions,account_deletions}.py`, `routes/{auth,me}.py`
- Site : `web/components/account/password-field.tsx` (déplacé), `web/app/sign-in/sign-in-form.tsx`, `web/app/sign-in/new/sign-up-form.tsx`, `web/app/me/profile/page.tsx`, `web/app/me/profile/password/`, `web/lib/api/{refusal.ts,openapi.json,schema.ts}`, `web/messages/{fr,en}.json`
- Tests : les fichiers des deux tableaux, `api/tests/test_contract.py`, `api/tests/services/test_accounts.py`
- Documents : `docs/{architecture,stories}.md`, `.env.example` (commentaire)
- Correction après la revue : `web/lib/api/refusal.ts`, `web/lib/review/outbox.ts`, leurs deux fichiers de tests, `web/app/me/profile/password/password-form.tsx`

## Acceptance tests

Les tests de service passent par une vraie base SQLite, comme tous ceux du projet : la transaction fait partie de ce qui est vérifié. Le compte vient de `sign_up`, jamais du faux Google.

| Criterion | Test (file › name) | Layer |
|---|---|---|
| AC1 | `api/tests/services/test_change_password.py` › `test_ac1_the_new_password_opens_the_account_and_the_old_one_does_not` | service |
| AC2 | `api/tests/routes/test_change_password_routes.py` › `test_ac2_the_other_devices_are_signed_out_and_this_one_stays` | route |
| AC3 | `api/tests/services/test_change_password.py` › `test_ac3_a_wrong_current_password_is_refused_and_attempts_are_limited` | service |
| AC4 | `api/tests/services/test_change_password.py` › `test_ac4_a_new_password_too_short_is_refused_and_the_old_one_stays` | service |
| AC5 | `api/tests/routes/test_change_password_routes.py` › `test_ac5_a_session_without_an_account_is_refused` | route |
| AC6 | `api/tests/services/test_change_password.py` › `test_ac6_a_blocked_sign_in_does_not_prevent_the_change` | service |

Ce qu'ils doivent contenir pour ne pas être creux :
- **AC2** : trois navigateurs, deux de la même personne et un d'une autre. Après le changement, `/api/me` répond `account` au premier, `nobody` au deuxième, `account` à l'autre personne.
- **AC3** : cinq mauvais mots de passe, puis le bon, refusé avec les minutes restantes ; accepté après le délai. L'ancien mot de passe connecte encore pendant ce blocage : les deux compteurs sont à part.
- **AC4** : 15 caractères, refusés avec la limite 16. L'ancien connecte encore, et l'autre session reste ouverte.
- **AC5** : un navigateur sans session, et un autre avec une session sans compte qui a créé un deck. Les deux reçoivent 401 `account_required`.
- **AC6** : le pseudonyme **et** l'adresse sont bloqués à la connexion avant le changement.

## Test strategy

Huit tests de plus, soit **14 sur 25**, dont deux ajoutés après la revue. Ils ne vont pas dans les fichiers gelés.

| Règle | Fichier |
|---|---|
| Un essai est compté même si la vérification échoue en route | `services/test_password_checks.py` |
| Un mot de passe remplacé pendant la vérification fait refuser le second changement | `services/test_password_checks.py` |
| Le bon mot de passe remet les essais à zéro | `services/test_password_checks.py` |
| Un compte Google est refusé (`account_without_password`), et son profil dit qu'il n'a pas de mot de passe | `services/test_password_checks.py` |
| L'ancien jeton de l'appareil utilisé ne marche plus après le changement | `routes/test_password_door.py` |
| Dans un navigateur : changer son mot de passe, voir l'autre navigateur déconnecté, puis s'y reconnecter avec le nouveau | `e2e/tests/change-password.spec.ts` |
| Revue : une erreur sans contenu est un refus, avec son code | `web/lib/api/refusal.test.ts` |
| Revue : seule la note en route est attendue ; les autres partent après le changement, réussi ou non | `web/lib/review/outbox.test.ts` |

Le test existant qui vérifie les 404 des modes `google` et `off` (`test_password_door.py`) reçoit la nouvelle route : une ligne de plus, pas un test de plus.

- **Pas de test de composant** : le formulaire n'a pas de logique à lui, et le scénario du navigateur le traverse.
- **Une fois, à la fin de l'exécution** : `make check`, puis `make test-turso`, car des requêtes changent de place et une transaction s'ajoute. `make test-stack` n'est pas nécessaire : ni Docker, ni configuration, ni en-têtes ne changent.
- **Au ship** : `make test-e2e` sur `change-password`, et sur `password` et `sign-in`, dont le champ est déplacé. La CI lance tout.
- **À surveiller** : la suppression de compte (`sign_out_everywhere` déplacé) et les tests de connexion (compteur commun).
- **Non vérifié ici** : un vrai gestionnaire de mots de passe, un lecteur d'écran, Safari et Firefox.

## Definition of Done

- Les six critères tenus, les six tests gelés non modifiés, ceux de s46 non plus.
- `make check` et `make test-turso` verts, inscrits dans `docs/verif/s47-change-password.md`.
- Écrans regardés dans les six thèmes et comparés au design.
- La PR dit : session neuve sur l'appareil utilisé, texte `account_required` changé, risque accepté, F14 à part.
- Revue passée. Fusion dans `dev` par une personne. Pas de mise en ligne avec cette story.
