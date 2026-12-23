---
validated: yes
---
# Plan — Story s49-first-admin

Branch: `feature/s49-first-admin`
Research: `docs/research/s49-first-admin.md` — à lire d'abord ; ce plan ne la répète pas.
Design : `docs/designs/s49-first-admin/design.md`, validé : tous les textes y sont. Les chemins `api/…` courts partent de `api/src/learning_app_api/`.

## Target story

Devenir le premier administrateur avec un code d'installation. Critères AC1 à AC10 : `docs/stories.md`, s49. Décisions : D-161, D-80, et D-166, proposée avec ce plan.

## Décisions du plan

### Données et réglage

| Sujet | Choix | Pourquoi |
|---|---|---|
| Tables | Migration `0029_administrators.py`, qui ajoute seulement deux tables. `administrators` (`Administrator`) : `user_id`, clé primaire, `users.id`, `CASCADE`. `used_install_codes` (`UsedInstallCode`) : `fingerprint`, clé primaire, et `used_at` | D-166. `erase_personal_rows` retire le rôle sans code de plus (AC8). Pas de date de nomination : un nouvel administrateur voit aussi les anciens signalements |
| Réglage | `INSTALL_CODE` : `SecretStr` facultatif, 200 caractères au plus (`INSTALL_CODE_MAX_CHARS`, dans `config.py`, repris par la route) | Le même maximum des deux côtés : sinon l'app démarre avec un code qu'on ne peut pas saisir |
| Nettoyage | `config.py` retire les espaces et retours à la ligne autour. S'il ne reste rien : `None`. Le service fait de même sur le code saisi. Rien d'autre : les majuscules comptent | Un code vide n'est jamais « égal » à un champ vide |
| En production | Dans `_holes_in_production`, **seulement si un code est donné** : `_is_weak` (32 caractères, pas `local-only…`), et différent de `SESSION_SECRET` et de `CRON_SECRET`. Le message nomme `INSTALL_CODE`, jamais sa valeur | AC4. `_is_weak` juge faible un secret absent : il ne s'appelle pas sur `None` |
| En développement | `docker-compose.yml` : `${INSTALL_CODE-local-only-install-code}`. Dans `.env.example`, la ligne reste **commentée** | Avec `-` et non `:-`, une valeur vide veut dire « personne ». Non commentée, elle viderait le code des stacks de test, qui lisent ce fichier |
| `ADMIN_GOOGLE_IDS` | `admin_google_ids`, `admins` et leur contrôle disparaissent. Une variable restée en place est ignorée (`extra="ignore"`) | AC7 |

### API

| Sujet | Choix | Pourquoi |
|---|---|---|
| Accès aux tables | `store/administrators.py` : `is_administrator(session, person)`, `add(session, person)`, `has_other(session, person)`, `is_used(session, fingerprint)`, `mark_used(session, fingerprint, *, now)` | `has_other` ne compte que les lignes `users` de type compte, sans suppression en cours |
| Cas d'usage | `services/administrators.py` : `is_admin(session, user) -> bool`, `is_last_admin(session, user) -> bool`, `become_admin(context, person, *, pseudonym, code, now) -> None` | s51 et s52 s'en servent tels quels |
| Où le rôle est lu | `reports.py` (`comment`, `read_removal`, `_admin`) et `read_profile` appellent `is_admin(session, user)`. L'ancienne fonction part | La règle y était écrite deux fois |
| Empreinte | SHA-256 simple, encodé avec `surrogatepass`. Comparaison des empreintes par `hmac.compare_digest` | D-166. Un demi-caractère, que seul un programme envoie, ne fait pas planter |
| Compter les essais | `count_install_code(context, person, *, now)` dans `limits.py`, genre `"install-code"`, sur `_count_attempt`. Par personne, avec `SIGN_IN_ATTEMPTS` et `SIGN_IN_WAIT_MINUTES`. **Pas de remise à zéro** en cas de réussite | Aucun réglage de plus. Une fois administrateur, on ne passe plus par là |
| Dernier administrateur | `DeletionPreview.last_admin: bool`, et dans `DeletionPreviewAnswer`. La suppression elle-même ne demande rien de plus | AC10. Deux administrateurs qui partent au même instant ne sont pas avertis : AC9 est le recours |

**Route** : `POST /api/me/administrator`, dans un nouveau `routes/administrators.py`, règle `Visitor`. Demande `NewAdministrator` : `pseudonym` (`Name`, celui affiché par la page) et `install_code` (`SecretStr`, 200 au plus), tous deux obligatoires. Réponse 204, vide.

| Refus | Statut | Quand | Coûte un essai |
|---|---|---|---|
| `account_required` | 401 | Pas de compte | Non |
| `account_being_deleted` | 403 | Suppression en cours : par `Visitor`, et de nouveau dans la transaction (`Forbidden`) | Non ; oui dans la transaction |
| `account_changed` | 409 | Le pseudonyme envoyé n'est plus celui de la session | Non |
| `already_admin` | 409 | A déjà le rôle. Le code n'est ni regardé, ni utilisé | Non |
| `install_code_blocked` | 429, `limit` en minutes, `Retry-After` | Trop d'essais, même avec le bon code | Non |
| `install_code_wrong` | 422, sans `limit` | Faux, vide, déjà utilisé ou absent de la configuration | Oui |
| `invalid_request` | 422 | Texte trop long ou manquant | Non |

- Ni `/api/instance` ni aucune réponse ne dit si un code est configuré.
- Contrat : `install_code` s'ajoute à `SECRET_FIELDS`, `NewAdministrator.install_code` à `ALLOWED`. Rien d'autre.

### Site

| Sujet | Choix |
|---|---|
| Page | `web/app/me/administrator/page.tsx`, à l'adresse `/me/administrator`. Aucun lien n'y mène. Sans compte : `Screen`, `Card`, `SignInLink destination="/me/administrator"` |
| Formes 2 et 3 | `administrator-screen.tsx`, composant client, reçoit `pseudonym` et `admin`. Il porte le `Screen`, pour donner le focus au titre (`titleRef`) quand le formulaire disparaît. Forme 3 si `admin`, ou dès que l'API a dit oui |
| Après l'envoi | Réussite et `already_admin` : forme 3, sans erreur. `account_changed` et `account_required` : `router.refresh()`, qui met à jour le nom ou montre la forme 1. Dans tous ces cas aussi, `router.refresh()` : « Moi » montre alors « Modération » |
| Zone `role="status"` | Présente dès la forme 2, vide |
| Suppression du compte | `page.tsx` passe `last_admin` à `DeleteForm`. `Message` `warning` sous l'introduction, et la même phrase en second paragraphe de `ConfirmButton` |
| Codes d'erreur | `install_code_wrong`, `install_code_blocked`, `account_changed`, `already_admin` : dans `ERROR_CODES` et les deux langues. `fieldOf(refusal, ["install_code"])` place les deux premiers sous le champ |

## Tasks (ordered)

1. [x] **Tests d'acceptation.** Les dix tests du tableau, avec des squelettes sans logique (réglage accepté sans contrôle, `become_admin` qui ne fait rien, route en 204, `last_admin` à faux). Les voir échouer sur leur assertion, les faire relire, les commiter seuls : `test(s49-first-admin): acceptance tests`.
2. [x] **Réglage.** `INSTALL_CODE` dans `config.py`, `.env.example`, `docker-compose.yml`. → AC4, et les cas ajoutés à `test_config.py`
3. [x] **Tables.** `store/tables.py`, migration `0029` relue à la main (`down_revision = "0028"`), `store/administrators.py`. → contrôle des migrations (`tests/store/test_migrate.py`)
4. [x] **Devenir administrateur.** `services/administrators.py`, `count_install_code`. → tests de `services/test_administrators.py`
5. [x] **Le rôle vient de la base.** `reports.py`, `read_profile` ; `admin_google_ids` et `admins` disparaissent du code, de `.env.example`, de `docker-compose.yml` et des tests. L'aide `administrator(context, pseudonym)` et les tests à rebrancher (voir « Test strategy »). → AC2, AC6, AC8, AC9, et `test_reports.py`
6. [x] **Dernier administrateur.** `is_last_admin`, `preview`, `DeletionPreviewAnswer`. → AC10
7. [x] **Route et contrat.** `routes/administrators.py`, `routes/__init__.py`, `test_contract.py`, `make contract`. → AC1, AC3, AC5, AC7, et `routes/test_administrators.py`
8. [x] **Page.** Les trois formes, codes d'erreur, textes du design. `UI check` : tous les états du tableau « États » du design.
9. [x] **Avertissement de suppression.** `UI check` : dernier administrateur, administrateur avec un autre, compte ordinaire ; la page et la fenêtre.
10. [x] **Navigateur et documents.**
    - `signInAsAdmin` (`e2e/tests/app.ts`) : voir « Test strategy ».
    - `docs/deployment.md` : voir « Le guide ».
    - `docs/architecture.md` : § 3 (deux tables), § 7 (rôle, code, essais ; une ligne « Rôle d'administrateur » au tableau RGPD), § 9 (`INSTALL_CODE` à la place de `ADMIN_GOOGLE_IDS`).
    - `docs/prd.md:68`. `docs/stories.md:11-12` : s48 est livrée. `docs/decisions/README.md` : la prochaine est la 167. ADR 161 : ligne « Completed or changed by: ADR 166 ».
    - Commentaires en tête de `services/reports.py` et dans `routes/me.py`, `.env.example:5`.

`UI check`, pour 8 et 9 : dans les six thèmes, à 320, 375 et 1024 px, en deux langues et au clavier. Plus `pnpm --dir web lint`.

### Le guide

- **Étape 4** : `INSTALL_CODE` à la place de `ADMIN_GOOGLE_IDS` dans le tableau. Le créer avec `openssl rand -hex 32`, **le ranger dans son gestionnaire de mots de passe**, puis le coller dans `vercel env add`. Ne pas reprendre la commande des autres secrets : elle n'affiche rien, et Vercel ne le remontre plus. L'enregistrer avant le premier déploiement évite d'en refaire un.
- **Étape 6**, « Nommer le premier administrateur » : s'inscrire, ouvrir `/me/administrator`, saisir le code, vérifier que la modération s'ouvre et reste introuvable pour un autre compte. Puis retirer la variable. Un seul administrateur suffit. Pour en nommer un autre : un nouveau code, puis redéployer.
- **Étape 6 aussi**, les deux requêtes `turso db shell` : lister les pseudonymes des administrateurs, et retirer le rôle à l'un d'eux. À lancer par la personne. Si un code tout neuf est refusé, quelqu'un l'a peut-être utilisé : lister d'abord.
- **Étape 7** : une base restaurée, ou la migration `0029` défaite, oublie les codes utilisés. Mettre un nouveau code, ou aucun. « Instant Rollback » remet les anciennes variables : un code jamais utilisé remarcherait.
- **Étape 8** : changer `SESSION_SECRET` ne fait pas oublier les codes d'installation utilisés, au contraire des codes de secours.
- **Étape 9** : « Ce code ne marche pas » → variable absente, pas redéployée, ou code déjà utilisé.
- **« Open points »** : « Deux administrateurs nommés » devient « Premier administrateur nommé, code retiré ». La mise en ligne attend s52.

## Run interdicts

- **Ne pas modifier les tests gelés.** s46 : `api/tests/test_password_mode.py`, `routes/test_password_routes.py`, `services/test_passwords.py`, `whole_database.py`. s47 : `services/test_change_password.py`, `routes/test_change_password_routes.py`. s48 : `services/test_recovery_codes.py`, `routes/test_recovery_routes.py`. Ni leurs fichiers dans `docs/tests/`. Leur diff reste vide.
- `make_settings` ne donne **pas** de code par défaut : chaque test qui en veut un le passe. Un défaut `local-only…` casserait les tests en production.
- Ne pas toucher à `_not_on_my_deck`, `_not_mine`, `seen_by` ni au texte du signalement : c'est s52. Ni liste, ni nomination, ni retrait dans l'app : c'est s51.
- `make_tombstone`, `users` et les tables existantes ne changent pas.
- Aucun nouveau paquet. `openapi.json` et `schema.ts` viennent de `make contract`, jamais à la main.
- Le code n'est jamais dans une adresse, un journal, une erreur, la base en clair ou ce que garde le navigateur. Formulaire en `method="post"`.
- Aucun lien vers `/me/administrator` dans l'app. Aucune notification.
- Ne lire ni copier aucun `.env` ; seul `.env.example` se modifie.
- Un test d'acceptation gelé qui semble faux arrête le travail.

## The point everything turns on

**Le code est vérifié, marqué comme utilisé et échangé contre le rôle dans une seule transaction d'écriture.**

L'ordre dans `become_admin` :
1. lecture : `require_account`, puis `account_changed`, puis `already_admin` ;
2. `count_install_code`, dans sa propre transaction ;
3. **une** transaction d'écriture : `require_account`, suppression en cours, `already_admin`, puis comparaison **et** `is_used`, toujours les deux ; sinon `install_code_wrong`. Enfin `mark_used` et `add`.

Où ce plan peut se tromper :
- **Vérifier `is_used` avant l'écriture.** Deux personnes passeraient ensemble. Le verrou est pris au début (`BEGIN IMMEDIATE`). La clé primaire ne suffit pas : elle donnerait une erreur 500, pas la même réponse que pour un code faux.
- **Une empreinte tirée de `key_for`.** AC2 tiendrait dans un test qui garde le même secret, et serait faux en vrai. Le test change donc le secret.
- **Compter avant d'exiger un compte, ou lever le refus dans la transaction du compteur** : la session sans compte coûterait des essais, ou aucun essai ne compterait.

Risques acceptés : une personne qui tient une session ouverte de mon compte peut m'empêcher de saisir le code pendant 15 minutes, et recommencer (comme s47). Qui crée plusieurs comptes a cinq essais avec chacun : sans effet sur un code tiré au hasard. Qui vole le code avant son usage devient administrateur.

## Files touched

- API : `config.py`, `store/{tables,administrators}.py`, `store/migrations/versions/0029_administrators.py`, `services/{administrators,limits,reports,accounts,account_deletion}.py`, `routes/{__init__,administrators,account_deletion,me}.py`
- Site : `web/app/me/administrator/{page,administrator-screen}.tsx`, `web/app/me/delete/{page,delete-form}.tsx`, `web/lib/api/{refusal.ts,openapi.json,schema.ts}`, `web/messages/{fr,en}.json`
- Tests : les fichiers des deux tableaux, plus ceux de « Tests existants à changer »
- Configuration et documents : `.env.example`, `docker-compose.yml`, `docs/{architecture,deployment,prd,stories}.md`, `docs/decisions/{161-designer-les-administrateurs,166-garder-le-role-d-administrateur,README}.md`

## Acceptance tests

Réglage : `api/tests/test_install_code.py`. Services : `api/tests/services/test_first_admin.py`. Routes : `api/tests/routes/test_first_admin_routes.py`. Base réelle. Le rôle ne s'y obtient que par le code, jamais par l'aide des tests.

| Criterion | Test (file › name) | Layer |
|---|---|---|
| AC1 | `test_first_admin_routes.py` › `test_ac1_the_install_code_opens_the_moderation` | route |
| AC2 | `test_first_admin.py` › `test_ac2_a_used_code_never_works_again` | service |
| AC3 | `test_first_admin_routes.py` › `test_ac3_every_refused_code_gets_the_same_answer_and_attempts_are_limited` | route |
| AC4 | `test_install_code.py` › `test_ac4_production_refuses_a_short_code_and_starts_without_one` | réglage |
| AC5 | `test_first_admin_routes.py` › `test_ac5_a_session_without_an_account_does_not_use_the_code` | route |
| AC6 | `test_first_admin.py` › `test_ac6_the_role_stays_with_the_account_not_the_pseudonym` | service |
| AC7 | `test_first_admin_routes.py` › `test_ac7_the_former_variable_names_nobody` | route |
| AC8 | `test_first_admin.py` › `test_ac8_an_erased_account_leaves_no_role` | service |
| AC9 | `test_first_admin.py` › `test_ac9_a_new_code_names_another_administrator` | service |
| AC10 | `test_first_admin.py` › `test_ac10_the_last_administrator_is_warned_and_can_leave` | service |

Ce qu'ils doivent contenir pour ne pas être creux :
- **AC1** : un compte à mot de passe. La modération est refusée avant et ouverte après, `profile.admin` compris. Une autre personne reste refusée.
- **AC2** : le seul administrateur est effacé, puis l'app « redémarre » avec un **autre** `SESSION_SECRET` : `replace(context, secret=…)`, comme s48. Une autre personne est refusée, et la base ne donne le rôle à personne.
- **AC3** : quatre cas, faux, vide, déjà utilisé, absent de la configuration. Même statut, même corps, mêmes en-têtes. Au sixième essai : `install_code_blocked`, 15 minutes, `Retry-After`, même avec le bon code, et aussi quand aucun code n'est configuré. Une autre personne passe avec le bon code.
- **AC4** : 31 caractères, refusé ; le message nomme `INSTALL_CODE` et ne contient pas la valeur. 32 caractères : l'app démarre **et le réglage est bien lu**. Sans code : elle démarre.
- **AC5** : une session avec un deck, et un navigateur sans session. Six fois chacun : jamais « bloqué ». Ensuite un compte se sert du même code.
- **AC6** : l'ancien pseudonyme est pris par une autre personne. Vérifier la modération **et** `read_profile`, pour les deux.
- **AC7** : `ADMIN_GOOGLE_IDS` posée dans l'environnement, au nom du compte du faux Google qui essaie. Signalements, retraits, retrait d'un deck, republication et état : tous en 403. C'est la matrice des refus ; elle n'est pas refaite ailleurs.
- **AC8** : deux administrateurs, par deux codes. La ligne existe avant, reste pendant le délai, disparaît à l'effacement. L'autre reste.
- **AC9** : même base, autre réglage. Le premier garde son rôle. L'ancienne valeur, remise dans la configuration, est refusée.
- **AC10** : vrai pour le seul administrateur ; faux avec un autre ; vrai si cet autre est en cours de suppression ; faux pour un compte ordinaire. La suppression est acceptée.

## Test strategy

Huit tests de plus, soit **18 sur 25**.

| Règle | Fichier |
|---|---|
| Deux personnes, le même code au même instant : une réussite, un `install_code_wrong`, une seule ligne dans `administrators` | `services/test_administrators.py` |
| Suppression demandée entre-temps : refusé par le service lui-même, et le code peut encore servir | `services/test_administrators.py` |
| Compte changé dans un autre onglet : refusé, et la base n'a pas bougé, compteur compris | `services/test_administrators.py` |
| Déjà administrateur, avec un nouveau code : `already_admin`, et une autre personne peut s'en servir | `services/test_administrators.py` |
| Des espaces et un retour à la ligne autour, dans le réglage ou à la saisie : le même code, utilisé une seule fois | `services/test_administrators.py` |
| Une ligne laissée par la version précédente, pour un compte effacé, ne compte pas comme autre administrateur | `services/test_administrators.py` |
| Le code n'est lisible ni dans la base, ni dans une réponse, ni dans les journaux au niveau `DEBUG` | `routes/test_administrators.py` |
| Chaque texte envoyé a une taille maximale, et un demi-caractère ne fait pas planter | `routes/test_administrators.py` |

**Deux personnes au même instant** : `Barrier(2)` et deux fils, un seul `Context`, sur le modèle de `test_recovery_rules.py`. Première barrière après `count_install_code`, donc après les contrôles de lecture. Seconde, avec un délai court, dans `is_used` : hors de la transaction, les deux passeraient. Pas deux `Database` dans le même processus : le pilote de Turso s'y bloquerait.

**Aide pour plusieurs administrateurs** : `administrator(context, pseudonym) -> UUID` dans `tests/services/conftest.py`, qui crée le compte et appelle `store.administrators.add`. s51 et s52 la reprendront.

**Tests existants à changer, aucun gelé, aucun de plus :**
- `tests/conftest.py` : `admin_google_ids` part de `make_settings`. Un réglage inconnu y est ignoré **sans erreur** : à la fin, `grep -rn "admin_google_ids" api` ne renvoie rien ;
- `tests/services/test_reports.py` : le compte `admin` et les cinq tests à plusieurs administrateurs passent par l'aide. Leurs assertions ne changent pas ;
- `tests/routes/test_reports.py` et `tests/routes/conftest.py` : `join` accepte des réglages, et « admin » saisit le code ;
- `tests/test_config.py` : les trois cas d'`ADMIN_GOOGLE_IDS` partent, remplacés par `local-only…`, égal à `SESSION_SECRET` et égal à `CRON_SECRET`. Un code trop long est refusé même en développement ;
- `tests/test_contract.py` : les champs surveillés, et `admin_google_ids` en moins.

**Navigateur : pas de scénario de plus.** `moderation.spec.ts` passe par la page et prouve l'effet. Le code ne sert qu'une fois par stack, et les deux écrans, ordinateur et téléphone, partagent le compte `admin@example.com` :
- `signInAsAdmin` se connecte, ouvre `/me/administrator`, saisit le code si le formulaire est là, puis attend le lien vers la modération. « Déjà administrateur » mène au même écran, donc l'ordre n'importe pas ;
- le code vient de `process.env.INSTALL_CODE`, sinon `local-only-install-code` ;
- **aucun autre test du navigateur ne saisit ce code**, et aucun ne supprime ce compte.

- **Pas de test de composant** : les écrans n'ont pas de règle à eux.
- **Une fois, à la fin de l'exécution** : `make check`, `make test-turso` (base) et `make test-stack` (`docker-compose.yml` change).
- **Au ship** : `make test-e2e` avec les filtres `"tests/moderation\.spec\.ts"` et `"tests/account-deletion\.spec\.ts"`. Sans `tests/` devant, le filtre prend toute la suite. La page est une route de plus : `pnpm --dir web build` aussi.
- **À regarder à la main** : la page sans code configuré est la même qu'avec un code.
- **Non vérifié ici** : la saisie d'un secret dans `vercel env add`, « Redeploy » avec une nouvelle valeur, un vrai gestionnaire de mots de passe, un lecteur d'écran.

## Definition of Done

- Les dix critères tenus, les dix tests gelés non modifiés, ceux de s46, s47 et s48 non plus.
- `make check`, `make test-turso` et `make test-stack` verts, inscrits dans `docs/verif/s49-first-admin.md`.
- Tous les états du design regardés, et comparés à lui.
- La PR dit : D-166 attend l'accord de la personne ; les risques acceptés ; le retour en arrière (la version précédente ignore les deux tables : personne n'administre pendant ce temps).
- Revue passée. Fusion dans `dev` par une personne. Pas de mise en ligne avant s52.
