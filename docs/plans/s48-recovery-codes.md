---
validated: yes
---
# Plan — Story s48-recovery-codes

Branch: `feature/s48-recovery-codes`
Research: `docs/research/s48-recovery-codes.md` — à lire d'abord ; ce plan ne la répète pas.
Design : `docs/designs/s48-recovery-codes/design.md`, validé : tous les textes y sont. Les chemins `api/…` courts partent de `api/src/learning_app_api/`.

## Target story

Retrouver son compte avec un code de secours. Critères AC1 à AC10 : `docs/stories.md`, s48. Décisions : D-159, D-160, D-164, et D-165, proposée avec ce plan.

## Décisions du plan

### API

| Sujet | Choix | Pourquoi |
|---|---|---|
| Table | `recovery_codes`, classe `RecoveryCodes` : `user_id` (clé primaire, `users.id`, `CASCADE`) et `sealed`, texte obligatoire. Migration `0028_recovery_codes.py`, qui ajoute seulement la table | D-165. `erase_personal_rows` l'efface sans code de plus (AC7) |
| Accès à la table | `store/recovery_codes.py` : `find_sealed(session, person) -> str \| None`, `replace_sealed(session, person, sealed)` | Une ligne créée ou réécrite |
| Forme d'un code | `domain/groups/codes.py` devient `domain/codes.py` : `new_code(choice, length)`, `read_code(text, length)`, `shown(code)` par groupes de 4. `GROUP_LENGTH = 8`, `RECOVERY_LENGTH = 16`, en dur | Même alphabet, même lecture. Les codes de groupe ne changent pas |
| Chiffrer | `services/recovery_codes.py`. `Fernet`, clé `key_for(f"recovery codes {person}")`. Codes sans tirets, un par ligne, chiffrés ensemble | D-165 |
| Ses fonctions | `give_codes(context, session, person) -> tuple[str, ...]` tire, chiffre, remplace, et rend les codes avec tirets. `read_codes(context, session, person) -> RecoveryCodes`. `opens(context, person, sealed, typed) -> bool` compare | Les seules à toucher la clé |
| État des codes | `RecoveryCodes(state, codes)`, `state` : `ready`, `none` ou `unreadable`, `codes` vide sauf `ready`. Seul `InvalidToken` donne `unreadable` | AC10 est un **état de la réponse, jamais un refus** : un refus effacerait la remise à zéro des essais |
| Comparer | `read_code`, puis `hmac.compare_digest` avec **tous** les codes. Texte qui n'est pas un code, ou codes illisibles : `False` | `compare_digest` lève une erreur sur un accent : ce serait un 500, donc une autre réponse |
| Donner des codes | `sign_up` (dans sa transaction) et `_set_password`, qui devient `_set_password(context, session, account, fingerprint) -> tuple[str, ...]` | Un seul endroit remplace un mot de passe. s53 en héritera |
| Se servir d'un code | `recover_account(context, *, identifier, code, new, visitor, now) -> SignedIn`, dans `services/accounts.py` | À côté de `sign_up` et de la connexion |
| Relire, renouveler | `see_recovery_codes(context, person, *, password, now)` et `renew_recovery_codes(…)`, mêmes arguments, rendent `RecoveryCodes`. `confirm_password`, puis `database.write()` : `confirmed_account`, puis `read_codes` ou `give_codes` | `confirmed_account` à **chaque** réussite, lecture comprise. Lire dans la même transaction : sinon un changement en cours donnerait les anciens codes |
| `SignedIn` | Gagne `recovery_codes: tuple[str, ...] = field(default=(), repr=False)`. `RecoveryCodes.codes` aussi en `repr=False` | Un objet affiché dans un journal ne montre rien |
| Trouver le compte | `store/accounts.py`, `find_with_codes(session, key) -> tuple[User, str] \| None` : une jointure stricte, avec la même condition que `find_by_sign_in_key`, mise en commun | Une seule requête, que le compte existe ou non |
| Refus commun | `recovery_wrong`, 422, sans limite : compte inconnu, sans mot de passe, sans codes, codes illisibles, code faux, déjà utilisé ou remplacé | AC3 |
| Compte Google | Relire et renouveler : `account_without_password`, 422, de s47 | Rien à ajouter |
| Compte en cours de suppression | Un code connecte, et n'annule rien. La règle `Visitor` ferme le reste, comme à la connexion | s46, D-80 |
| Codes après un changement de mot de passe | `PUT /api/auth/password` garde son 204 vide. Le site demande ensuite les codes par la route « relire », avec le nouveau mot de passe | AC8 sans toucher un test gelé. Les anciens codes sont déjà remplacés, même si cette demande échoue |

### Routes, dans `routes/auth.py`, règle `Visitor`

| Route | Demande | Réponse | Refus |
|---|---|---|---|
| `POST /auth/sign-up` | Inchangée | 201 `SignedInWithCodes` : `destination`, `recovery_codes` | Inchangés |
| `POST /auth/recovery` | `Recovery` : `identifier` (`Email`), `recovery_code` (`SecretStr`, 100 caractères au plus), `new_password` (`Password`), `destination` facultative | 200 `SignedInWithCodes`, avec le cookie de `_arrive` | 404 `not_found`, 429 `too_many_requests`, 422 `password_too_short`, `password_too_long`, `recovery_wrong` |
| `POST /auth/recovery-codes`, relire | `TypedAgain` : `current_password` | 200 `RecoveryCodesAnswer` : `state`, `recovery_codes` | 401 `account_required`, 404, 429 `too_many_requests` ou `current_password_blocked`, 422 `current_password_wrong`, `account_without_password` |
| `PUT /auth/recovery-codes`, renouveler | `TypedAgain` | 200 `RecoveryCodesAnswer`, toujours `ready` | Les mêmes |

- Jamais de `GET`. Ces quatre réponses portent `Cache-Control: no-store`. La réponse de la connexion ne change pas.
- Contrat : `recovery_code` et `recovery_codes` s'ajoutent à `SECRET_FIELDS`. `ALLOWED` gagne `Recovery.recovery_code`, `Recovery.new_password`, `TypedAgain.current_password`, `SignedInWithCodes.recovery_codes` et `RecoveryCodesAnswer.recovery_codes`, rien d'autre.

### Compteurs et réglages

| Compteur | Compté par | Remis à zéro |
|---|---|---|
| Connexions par adresse IP, existant | Inscription, connexion, changement, **relire et renouveler** (`_password_door`) | Chaque minute |
| Codes par adresse IP, **nouveau et à part** : `count_recovery_address`, type `"recovery address"` | `POST /auth/recovery` seulement, avant tout le reste | Chaque minute |
| Mot de passe retapé, par personne, existant | Relire, renouveler, changer | Par `confirmed_account` à chaque réussite, et par `recover_account` |
| Essais de connexion par identifiant, existant | La connexion seule | **Pas** par un code : AC9 le traverse, il ne le lève pas |

- `_recovery_door` : 404 sans `password_sign_in`, puis ce compteur. La partie commune avec `count_sign_in_address` est sortie dans une fonction. Pas de compteur par compte : un tiers bloquerait la personne.
- **`RECOVERY_CODES`** = 8, de 2 à 20. 2 au moins, car les textes parlent de plusieurs codes. Ne vaut que pour les séries suivantes.
- **`RECOVERY_RATE_LIMIT_ADDRESS`** = 60 par minute, 1 au moins. Aucune mesure derrière ce chiffre.
- Les deux vont dans `config.py`, `.env.example`, `docker-compose.yml` et le tableau des réglages de `docs/architecture.md`. La limite est relevée à 100000 dans `E2E_STACK` (`Makefile`), comme les autres.

### Site

| Sujet | Choix |
|---|---|
| Bloc commun | `web/components/account/recovery-codes.tsx`, `RecoveryCodes({ codes, seeAgain })`. Pas dans `components/ui`, donc rien à ajouter à `/design` |
| Codes à la place d'un écran | `web/components/account/codes-screen.tsx`, `CodesScreen({ about, codes, destination })` : `Screen`, texte, bloc, « Continuer ». Sert à l'inscription et à « Mot de passe oublié » |
| `Screen` | Deux options, sans effet par défaut : `titleRef`, pour donner le focus au titre, et `back.leave`, appelé par `onNavigate` de `Link` à la place de la navigation |
| Quitter les codes | « Continuer » et le lien « Decks » : `window.location.replace` |
| Inscription | `sign-up-screen.tsx`, composant client, prend à `page.tsx` son `Screen`, le formulaire et « Déjà un compte ? », et montre `CodesScreen` une fois le compte créé. `page.tsx` garde la lecture de l'instance et le 404 |
| « Mot de passe oublié » | `web/app/sign-in/recovery/{page.tsx,recovery-screen.tsx}`, même découpage. 404 sans `password_sign_in`. `?next=` gardé dans les deux sens |
| Compte | `web/app/me/profile/recovery-codes/{page.tsx,account-codes.tsx}`. Mêmes renvois que `password/page.tsx` |
| Changement | `password-form.tsx` : formulaire, puis attente, codes ou « pas reçus ». Le texte `about` y entre, depuis `page.tsx` : il disparaît avec le formulaire. La demande des codes part **après** `ratings.hold`, pas dedans. Tout ce qui n'est pas `ready` compte comme « pas reçus » |
| Codes d'erreur | `recovery_wrong` (API). `copy_failed`, `recovery_unanswered`, `renewal_unanswered`, `codes_not_received` (site seul). Tous dans `ERROR_CODES` et les deux langues |
| Réponse perdue | Pour `network` et `unexpected` seulement, le site change le texte et garde `detail: shownCode(refusal)`. Pour `codes_not_received` : tout refus |
| Mot de passe gardé | Dans l'état du composant, jamais ailleurs. Vidé quand on quitte l'écran |
| Refus du renouvellement | `onConfirm` ramène au mot de passe avec l'erreur et rend `undefined` : la fenêtre disparaît, les codes aussi |

## Tasks (ordered)

1. [x] **Tests d'acceptation.** Les dix tests du tableau, avec des squelettes sans logique. Les voir échouer sur leur assertion, les faire relire, les commiter seuls : `test(s48-recovery-codes): acceptance tests`.
2. [x] **Codes.** Déplacer et généraliser `domain/codes.py`. Adapter `services/group_links.py` et `test_codes.py`. → test de la longueur 16, et tests des liens de groupe inchangés
3. [x] **Table.** `store/tables.py`, migration `0028` relue à la main, `store/recovery_codes.py`, `find_with_codes`. → contrôle des migrations (`tests/store/test_migrate.py`), AC7
4. [x] **Service et réglages.** `services/recovery_codes.py`. Les deux réglages dans `config.py`, `.env.example`, `docker-compose.yml`, `Makefile`. → ligne recopiée illisible, `test_config.py`
5. [x] **Cas d'usage.** `services/accounts.py` : `sign_up`, `_set_password`, `recover_account`, `see_recovery_codes`, `renew_recovery_codes`. `services/limits.py` : `count_recovery_address`. → AC6 à AC10, deux envois au même instant
6. [x] **Routes et contrat.** Les routes ci-dessus, `_recovery_door`, `no-store`, `test_contract.py`, `make contract`. → AC1 à AC5
7. [x] **Bloc commun et inscription.** `recovery-codes.tsx`, `codes-screen.tsx`, `Screen`, `sign-up-screen.tsx`, codes d'erreur, tous les textes du design, `forgottenPassword` compris. `UI check` : états 1 à 3, et `/sign-in/new`.
8. [x] **« Mot de passe oublié ».** La page, et le lien sur `/sign-in`. `UI check` : états 4 à 11, et `/sign-in`.
9. [x] **Compte.** Page des codes, lien dans « Mon profil », suite du changement de mot de passe, `Password.about`. `UI check` : états 12 à 28, et `/me/profile`.
10. [x] **Navigateur et documents.** Le scénario neuf et les deux à adapter (voir « Test strategy »). Puis :
    - `docs/deployment.md`, étape 8 : changer `SESSION_SECRET` rend **tous** les codes illisibles. Prévenir les personnes avant, et leur dire d'en demander de nouveaux après. Qui a aussi oublié son mot de passe perd son compte. Si le secret n'a pas fuité, ne pas le changer sans raison ;
    - `docs/architecture.md` : § 3 (table), § 7 (codes, compteur à part, « à venir avec s48 » à retirer, les deux tableaux), § 9 (réglages) ;
    - `docs/stories.md`, lignes 11 et 12 : s47 est livrée. `docs/decisions/README.md` : la prochaine est la 166.

`UI check`, pour 7 à 9 : dans les six thèmes, à 320, 375 et 1024 px, en deux langues et au clavier. Plus `pnpm --dir web lint`.

## Run interdicts

- **Ne pas modifier les tests gelés.** s46 : `api/tests/test_password_mode.py`, `routes/test_password_routes.py`, `services/test_passwords.py`, `whole_database.py`. s47 : `services/test_change_password.py`, `routes/test_change_password_routes.py`. Ni `docs/tests/s46-password-sign-in.md`, ni `docs/tests/s47-change-password.md`. Leur diff reste vide.
- Ne pas toucher au 204 du changement, à `Profile`, à la réponse de la connexion ni à ses compteurs.
- Aucun nouveau paquet. Aucune colonne ni table modifiée : `0028` ajoute, c'est tout.
- `hash_password` et `matches` jamais dans `database.write()`.
- Aucun code ni mot de passe dans une adresse, un journal, une erreur, un `localStorage` ou un cookie.
- Ne pas dire « codes illisibles » ou « pas de codes » sur « Mot de passe oublié » : cela révélerait un compte.
- Rien de s53 : ni questions, ni annonce. Pas de notification quand un code sert.
- Ne lire ni copier aucun `.env` ; seul `.env.example` se modifie.
- Un test d'acceptation gelé qui semble faux arrête le travail.

## The point everything turns on

**Un code se vérifie et se remplace dans la même transaction d'écriture, après le calcul lent, et tous les refus ont fait le même travail.**

L'ordre dans `recover_account` :
1. le nouveau mot de passe est bien formé : avant de regarder le compte, donc le code n'est pas perdu ;
2. `hash_password(new)`, pour tout le monde, hors transaction ;
3. **une** transaction d'écriture : `find_with_codes`, `opens`, sinon `recovery_wrong` ; puis `_set_password`, `forget_password_checks`, `_enter`.

Où ce plan peut se tromper :
- **Vérifier avant la transaction.** Deux envois du même code passeraient tous les deux. Le verrou est pris au début (`BEGIN IMMEDIATE`) : le second lit la nouvelle série.
- **Sortir plus tôt pour un compte inconnu ou un code mal formé.** La durée le dirait.
- **Lever un refus après `confirmed_account`** : la sixième lecture avec le bon mot de passe serait bloquée.
- **Oublier l'inscription** : elle ne passe pas par `_set_password`.

Risques acceptés (D-160, s47) : qui trouve un code et connaît le pseudonyme prend le compte sans délai. Qui tient une session ouverte peut bloquer 15 minutes « relire » et « renouveler », en se trompant cinq fois.

## Files touched

- API : `domain/codes.py` (déplacé), `services/{recovery_codes,accounts,limits,group_links}.py`, `store/{tables,accounts,recovery_codes}.py`, `store/migrations/versions/0028_recovery_codes.py`, `routes/auth.py`, `config.py`
- Site : `web/components/screen.tsx`, `web/components/account/{recovery-codes,codes-screen}.tsx`, `web/app/sign-in/page.tsx`, `web/app/sign-in/new/{page,sign-up-form,sign-up-screen}.tsx`, `web/app/sign-in/recovery/`, `web/app/me/profile/page.tsx`, `web/app/me/profile/recovery-codes/`, `web/app/me/profile/password/{page,password-form}.tsx`, `web/lib/api/{refusal.ts,openapi.json,schema.ts}`, `web/messages/{fr,en}.json`
- Tests : les fichiers des deux tableaux, plus `api/tests/test_contract.py`
- Configuration et documents : `.env.example`, `docker-compose.yml`, `Makefile`, `docs/{architecture,deployment,stories}.md`, `docs/decisions/{165-garder-les-codes-de-secours,README}.md`

## Acceptance tests

Services : `api/tests/services/test_recovery_codes.py`. Routes : `api/tests/routes/test_recovery_routes.py`. Base réelle, comptes créés par `sign_up`.

| Criterion | Test (file › name) | Layer |
|---|---|---|
| AC1 | `test_recovery_routes.py` › `test_ac1_signing_up_gives_the_codes_of_the_account` | route |
| AC2 | `test_recovery_routes.py` › `test_ac2_a_code_opens_the_account_and_replaces_the_password_and_the_codes` | route |
| AC3 | `test_recovery_routes.py` › `test_ac3_every_refusal_looks_the_same_and_attempts_are_limited` | route |
| AC4 | `test_recovery_routes.py` › `test_ac4_the_codes_are_only_shown_after_the_right_password` | route |
| AC5 | `test_recovery_routes.py` › `test_ac5_no_code_is_readable_anywhere_else` | route |
| AC6 | `test_recovery_codes.py` › `test_ac6_new_codes_replace_the_old_ones_or_come_first` | service |
| AC7 | `test_recovery_codes.py` › `test_ac7_an_erased_account_leaves_no_code` | service |
| AC8 | `test_recovery_codes.py` › `test_ac8_a_change_of_password_replaces_the_codes` | service |
| AC9 | `test_recovery_codes.py` › `test_ac9_a_code_works_while_the_sign_in_is_blocked` | service |
| AC10 | `test_recovery_codes.py` › `test_ac10_unreadable_codes_are_told_and_can_be_replaced` | service |

Ce qu'ils doivent contenir pour ne pas être creux :
- **AC1** : 8 codes différents, de la forme `XXXX-XXXX-XXXX-XXXX`, les mêmes que ceux relus ensuite. Le texte à l'écran et la copie : scénario du navigateur.
- **AC2** : trois navigateurs, dont deux de la même personne et celui d'une autre. Une fois par le pseudonyme, une fois par l'adresse, en minuscules et sans tirets. L'ancien mot de passe, le code utilisé et un autre de la série sont refusés ; un nouveau code marche. L'autre personne reste connectée.
- **AC3** : compte inconnu, compte du faux Google, compte sans codes, codes illisibles, code faux, texte accentué, code déjà utilisé. Même statut, même corps, mêmes en-têtes, et le même calcul (`record_fingerprints`). Puis la limite par adresse IP, atteinte pour un compte connu comme pour un inconnu ; une autre adresse passe.
- **AC4** : relire **et** renouveler, avec un mauvais mot de passe, sans session, et avec une session sans compte. Aucun code dans ces réponses, et la série n'a pas changé.
- **AC5** : avec tirets et sans, après inscription, relecture, renouvellement et code utilisé. Base (`places_of`), `/api/me`, connexion, export, demande mal formée, journaux au niveau `DEBUG`.
- **AC6** : un compte avec codes et un compte dont on a retiré la ligne. Avec `recovery_codes=3`, la nouvelle série en a 3. Un ancien code est refusé, un nouveau marche.
- **AC7** : la ligne existe avant l'effacement, et celle d'une autre personne reste.
- **AC8** : la série relue avec le nouveau mot de passe est différente ; un ancien code est refusé, un nouveau marche.
- **AC9** : le pseudonyme **et** l'adresse sont bloqués. Le code marche ; la connexion reste bloquée ensuite.
- **AC10** : même base, autre secret. `unreadable`, sans code, **six fois de suite** sans blocage. Puis un renouvellement, et un nouveau code marche.

## Test strategy

Treize tests de plus, soit **23 sur 25**. Deux restent pour la revue.

| Règle | Fichier |
|---|---|
| Un code a 16 caractères, se montre par groupes de 4, et se relit | `domain/test_codes.py` |
| Le même code envoyé deux fois au même instant : une réussite, un `recovery_wrong`, une seule session ouverte | `services/test_recovery_rules.py` |
| Un nouveau mot de passe trop court ne coûte pas le code, et se dit de la même façon pour un compte inconnu | `services/test_recovery_rules.py` |
| Une ligne recopiée sur un autre compte est illisible, et n'ouvre rien | `services/test_recovery_rules.py` |
| Chaque refus fait le même nombre de requêtes SQL | `services/test_recovery_rules.py` |
| Un code remet à zéro les essais du mot de passe retapé | `services/test_recovery_rules.py` |
| Les decks créés sans compte suivent la personne qui entre avec un code | `services/test_recovery_rules.py` |
| Un compte Google : `account_without_password`, pour relire et pour renouveler | `services/test_recovery_rules.py` |
| Compte en cours de suppression : un code connecte, la suppression reste prévue, le reste est fermé | `routes/test_recovery_door.py` |
| Les deux compteurs par adresse IP sont à part, dans les deux sens | `routes/test_recovery_door.py` |
| Chaque texte envoyé a une taille maximale | `routes/test_recovery_door.py` |
| `no-store` sur les quatre réponses qui portent des codes | `routes/test_recovery_door.py` |
| Navigateur : s'inscrire, copier ses codes, se servir d'un code ailleurs, voir le premier navigateur déconnecté, relire les nouveaux codes | `e2e/tests/recovery-codes.spec.ts` |

**Deux envois au même instant** : `Barrier(2)` et deux fils, un seul `Context`, sur le modèle de `test_sign_in_rules.py`. La barrière est dans `accounts.hash_password`, remplacé pour ce test : les deux demandes ont fini leur calcul quand la transaction commence. Une vérification faite avant le calcul laisserait passer les deux. Le même test tourne sur SQLite et, par `make test-turso`, sur Turso. Pas deux `Database` dans un même processus : le pilote de Turso s'y bloquerait.

**Tests existants à changer, aucun gelé, aucun de plus :**
- `routes/test_password_door.py`, 404 des modes `google` et `off` : les trois nouvelles routes ;
- `test_contract.py` : les champs surveillés ; `domain/test_codes.py` : la longueur devient un argument ;
- `e2e/tests/password.spec.ts` : l'écran des codes et « Continuer » avant `/decks?added=1` ;
- `e2e/tests/change-password.spec.ts` : la même chose avant `/decks`, puis les nouveaux codes après le changement.

`e2e/tests/app.ts` et `sign-in.spec.ts` passent par le faux Google, sans codes : ils ne changent pas.

- **Pas de test de composant** : les écrans n'ont pas de règle à eux.
- **Une fois, à la fin de l'exécution** : `make check`, `make test-turso` (base) et `make test-stack` (`docker-compose.yml` change).
- **Au ship** : `make test-e2e` avec les filtres `"tests/recovery-codes\.spec\.ts"`, `"tests/password\.spec\.ts"`, `"tests/change-password\.spec\.ts"` et `"tests/sign-in\.spec\.ts"`. Sans `tests/` devant, le filtre prend toute la suite : le chemin du dossier contient le nom de la story.
- **À regarder à la main** : le bouton « Précédent » après « Continuer », dans Chromium. `make dev-api` n'a pas de secret fixe : les codes y deviennent illisibles à chaque démarrage, ce qui montre l'état 19.
- **Non vérifié ici** : la copie dans Safari, un vrai gestionnaire de mots de passe, un lecteur d'écran, et le verrou avec deux processus sur Turso.

## Definition of Done

- Les dix critères tenus, les dix tests gelés non modifiés, ceux de s46 et s47 non plus.
- `make check`, `make test-turso` et `make test-stack` verts, inscrits dans `docs/verif/s48-recovery-codes.md`.
- Les 28 états et les trois écrans dérivés regardés, et comparés au design.
- La PR dit : D-165 attend l'accord de la personne ; les risques acceptés ; le retour en arrière (la version précédente ignore la table : un mot de passe changé avec elle laisserait les anciens codes valables ; rien n'est en ligne).
- Revue passée. Fusion dans `dev` par une personne. Pas de mise en ligne avec cette story.
