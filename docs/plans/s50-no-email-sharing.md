---
validated: yes
---
# Plan — Story s50-no-email-sharing

Branch: `feature/s50-no-email-sharing`
Research: `docs/research/s50-no-email-sharing.md` — à lire d'abord ; ce plan ne la répète pas.
Design : `docs/designs/s50-no-email-sharing/design.md`, validé : tous les textes y sont. Les chemins `api/…` courts partent de `api/src/learning_app_api/`. Lignes relues sur `6057f61`. s52 (`8062703`) passe avant : dans les documents, chercher le texte cité, pas la ligne.

## Target story

Partager et inviter par pseudonyme seulement, tant que l'instance ne vérifie pas les adresses. Critères AC1 à AC5 : `docs/stories.md`, s50. Décisions : D-163, D-62, D-64. Aucun nouvel ADR : D-163 dit déjà la règle, et rien de structurel ne s'y ajoute. La prochaine décision reste la 167.

**Déjà répondu par la personne** : une phrase dans l'aperçu ; le premier appui ouvre l'aperçu, le second envoie ; le refus ne nomme pas l'e-mail.

## Décisions du plan

### Le mode

| Sujet | Choix | Pourquoi |
|---|---|---|
| Règle | Propriété `Settings.share_by_address`, à côté de `password_sign_in` (`config.py`) : `auth_mode in ("google", "mock")`. Donc fausse avec `password` et `off` | La liste nomme les modes où l'adresse est prouvée. Un mode ajouté plus tard sera fermé par défaut. Ne pas écrire « pas de mot de passe » : Google viendra à côté |
| Réglage | Aucun de plus. Une ligne de commentaire sous `AUTH_MODE` dans `.env.example` | Un interrupteur permettrait de contredire D-163. `AUTH_MODE` est déjà ce réglage |
| Contrat | `Instance.share_by_address: bool` (`routes/instance.py`), même nom, après `google_sign_in` | `google_sign_in` est faux avec le faux Google, `password_sign_in` est vrai avec lui : aucun ne suffit |
| Qui la lit, API | `share` (`services/sharing.py`), `_read` (`services/groups.py`), `get_instance`. Rien d'autre | Une adresse n'entre que par là |
| Qui la lit, site | `access-panel.tsx`, qui lit déjà l'instance ; `groups/[id]/page.tsx`, qui la lit déjà pour les responsables ; `groups/new/page.tsx`, à faire lire par `getInstance()`. Ils passent `byAddress: boolean`, obligatoire, à `ShareForm` et `InviteesForm` | |

### Ce qui est une adresse

**Une seule règle : `looks_like_email` (`domain/accounts.py:39`), inchangée.** Elle sert déjà au partage, à la liste et à la connexion. Ne pas la modifier ni en écrire une autre : `sign_in_key` compte les essais de connexion avec elle.

| Saisie | Une adresse ? | Sans Google, partage | Sans Google, liste |
|---|---|---|---|
| `nina@example.com`, avec des espaces autour ou en majuscules | Oui | `share_needs_pseudonym` | `unknown` |
| `<nina@example.com>`, `mailto:nina@example.com` | Oui | `share_needs_pseudonym` | `unknown` |
| `@nina` | Non, un pseudonyme | Partagé, si `nina` existe | `pseudonym` |
| `nina@example` (sans point), `@nina@example.com` | Non | `person_unknown` | `unknown` |
| `Nina <nina@example.com>`, espace à l'intérieur | Non | `person_unknown` | `unknown` |
| `nina＠example.com`, `nina@example．com` (pleine largeur) | Non | `person_unknown` | `unknown` |

Vérifié en exécutant le code d'aujourd'hui avec `AUTH_MODE=password` : `person_unknown` et rien de gardé pour chaque « Non », sauf `@nina`. Les « Oui » y sont encore acceptés. Rien n'est donc gardé après un refus, et la réponse ne dépend d'aucun compte : un pseudonyme n'a jamais de `@` à l'intérieur. Deux textes de refus possibles, donc, mais aucun ne renseigne sur personne. Ne pas ramener la pleine largeur à la forme ordinaire : cela changerait la connexion.

### Partager

`share`, dans cet ordre : `require_account` (401), `reached` (404 ou 403), `can_give` (403), **puis le refus**, puis `check_content` et le reste, inchangés.

| Sujet | Choix | Pourquoi |
|---|---|---|
| Refus | `if looks_like_email(to) and not context.settings.share_by_address: raise Refused("share_needs_pseudonym")` | 422 et `{"detail": "share_needs_pseudonym"}`, sans `limit` ni en-tête de plus. Le contrat déclare déjà ce 422 |
| Place | Après les droits, avant `check_content`, avant toute lecture d'une personne et avant `share_with_self` | Qui n'a pas le droit reçoit la réponse d'aujourd'hui. Ma propre adresse répond comme les autres (AC3) |
| Essais | Rien à faire : chaque écriture est comptée par session et par adresse IP avant la route (`auth/limits.py`), sans regarder la réponse | Une adresse coûte donc le même essai, avec ou sans compte |

### Inviter dans un groupe

| Sujet | Choix | Pourquoi |
|---|---|---|
| Où | `read_invitees(text, known, *, max_lines, addresses: bool = True)`. Si `addresses` est faux, une adresse devient `Line.UNKNOWN`, avec `value=""` | Dans la lecture, pas après : écrite deux fois, elle resterait « doublon » |
| Défaut `True` | Pour ne pas modifier `test_invitees.py`. Un seul appelant, `_read`, qui passe toujours `context.settings.share_by_address` | AC2 devient rouge si `_read` l'oublie |
| Aperçu | Toute adresse, la mienne comprise, est `unknown` et ne compte pas dans `to_invite` | AC2, AC3 |
| Confirmation directe par l'API, sans aperçu | Rien de plus : `create_group` et `invite` passent par `_invite`, qui relit la liste avec `_read` et n'envoie que `read.valid`. Réponse 201, ou 200 avec `sent` sans les adresses | L'API ne refuse pas une liste mêlée : AC2 veut que les pseudonymes partent |

### Invitations par adresse déjà en base

**Elles peuvent exister, en local seulement** : base servie avec le faux Google, ou en mode mot de passe depuis s46. Rien n'est en ligne.
- Une inscription par mot de passe avec cette adresse n'ouvre rien : `invitations_to`, `find_by_email` et `verified_email` exigent un `google_id`, et `sign_up` n'appelle pas `tell_waiting_shares`. Prouvé par AC10 de s46, figé.
- **On n'y touche pas** : ni migration, ni effacement. Leur auteur les voit et peut les annuler. Le passage quotidien les efface après 30 jours, 60 pour un groupe. Un nouvel essai avec la même adresse est refusé et ne change pas l'ancienne.

### Site

| Sujet | Choix |
|---|---|
| Libellé, `share-form.tsx` | `t(byAddress ? "to" : "toPseudonym")`. Le refus passe déjà par `errorText` sous le champ ; focus et texte gardés : rien à écrire |
| Aide, `invitees-form.tsx` | `t(byAddress ? "inviteesHint" : "inviteesHintPseudonyms")` |
| Phrase de l'aperçu | `inviteOthers`, si `!byAddress` et au moins une ligne `unknown` |
| Envoi sans aperçu, deux modes | Liste non vide et pas encore vue : demander l'aperçu. Aucune ligne `unknown` : envoyer aussitôt. Sinon : ne rien envoyer, montrer l'aperçu et `notSentYet`. Aperçu refusé : montrer l'erreur, ne rien envoyer |
| « Vu » | Garder **le texte** qui a donné l'aperçu, et le comparer à la liste au moment d'envoyer. Un simple booléen serait faux si la liste change pendant que l'aperçu arrive |
| Ancien message | `setSent(undefined)` au début de chaque envoi : sinon « 2 invitations envoyées. » resterait au-dessus de « Rien n'est encore envoyé » |
| Zone `aria-live="polite"` | Toujours présente, même vide. Dedans, dans l'ordre : `notSentYet` (`Message` `warning`), le nombre, `inviteOthers`, les lignes. « Voir l'aperçu » et une modification de la liste retirent `notSentYet` |

**Textes** (`web/messages/fr.json` et `en.json`, mots du design) :

| Clé | Changement |
|---|---|
| `Access.toPseudonym`, `Groups.inviteesHintPseudonyms`, `Groups.inviteOthers` | Nouvelles |
| `Groups.notSentYet` | Nouvelle : `{count, plural, …}` et `{button}`, rempli par `t("create")` ou `t("invite")` |
| `Errors.share_needs_pseudonym` | Nouvelle, et dans `ERROR_CODES` (trié) |
| `Errors.person_unknown` | Raccourci, deux langues, deux modes |
| `Groups.inviteesHint`, `Groups.lines.pseudonym` | **Anglais seulement** : « Usernames or email addresses, … », « username » |
| `Access.to`, `.aboutTo`, `.shared`, `.onlyYou`, `.cancelWarning`, `Groups.lines.address` | Inchangés |

**AC4, écrans et textes concernés.** Trois pages d'accès (`/decks`, `/cards`, `/labels` + `/[id]/access`), `/groups/new`, `/groups/[id]`. Textes qui y parlent d'adresse : `Access.to`, `Groups.inviteesHint` et `Errors.person_unknown`, à changer ; `Access.shared`, `Access.onlyYou`, `Access.cancelWarning` et `Groups.lines.address`, qui ne s'affichent que si une adresse a été acceptée. L'app n'a pas de page d'aide. Restent, car l'adresse y sert à se connecter : connexion, inscription, code de secours, « Moi », faux Google. « Aucun e-mail », dans les réglages de notifications, reste vrai.

## Tasks (ordered)

1. [x] **Tests d'acceptation.** AC1, AC2, AC3 et AC5. Aucun squelette : toutes les fonctions existent, et le champ absent se lit par `.get`. Les voir échouer sur leur assertion, les faire relire, les commiter seuls : `test(s50-no-email-sharing): acceptance tests`.
2. [x] **Le mode.** `config.py`, `routes/instance.py`, `.env.example`. → AC5, et le test « modes »
3. [x] **Partager.** `share` et sa docstring. → AC1, et le test « droits »
4. [x] **Inviter.** `read_invitees`, `_read`. → AC2, AC3, et le test « saisies »
5. [x] **Contrat.** Docstrings de `NewAccess` (`routes/sharing.py`) et de `NewGroup` (`routes/groups.py`) : une adresse seulement si `share_by_address`. Puis `make contract`.
6. [x] **Écran de partage.** Libellé, code d'erreur, textes. → `refusal.test.ts`, `messages.test.ts`, et le test « textes »
7. [x] **Liste d'invités.** Aide, phrase, envoi en deux temps, zone annoncée. → test du navigateur, écrit ici et lancé au ship
8. [x] **AC4.** Le `UI check` ci-dessous, sur les deux stacks. `pnpm --dir web lint`.
9. [x] **Documents.** Voir « Les documents ».

### `UI check` d'AC4 (tâche 8)

La suite du navigateur tourne sur le faux Google : elle ne peut pas voir AC4. On le prouve sur une stack sans Google :

```bash
AUTH_MODE=password API_PORT=8050 WEB_PORT=3050 docker compose -p learning-app-s50 --env-file .env.example up --build --wait
```

Avec `--env-file`, aucun `.env` n'est lu, et la valeur du shell l'emporte (vérifié avec `docker compose config`). À la fin : la même commande avec `down --volumes`, `-p` compris. Comptes en `example.com`, mots de passe tirés au hasard.

1. **Un script Playwright jetable**, hors du dépôt : ouvrir les cinq pages en français et en anglais, sur une base neuve, et chercher `/e-?mail|adresse|address/i` dans `main` (textes, libellés, aides, noms accessibles). Résultat attendu : rien. Le refaire après une adresse refusée, un pseudonyme inconnu et un aperçu : la seule adresse visible est celle qui vient d'être tapée.
2. **Preuve que le script voit quelque chose** : le même, sur la stack au faux Google, doit trouver le libellé et l'aide.
3. **À regarder** : tous les états des deux tableaux du design, dans les six thèmes, à 320 et 375 px, au clavier. Le focus reste sur le bouton après le premier appui. La zone vide ne laisse pas de trou gênant.

Sorties et captures dans `.ztp/evidence/s50-no-email-sharing/`, résumé dans `docs/verif/s50-no-email-sharing.md`.

### Les documents

| Fichier | Changement |
|---|---|
| `docs/prd.md`, « Je désigne un utilisateur par… » | Par son pseudonyme exact. Avec Google seulement, aussi par son adresse e-mail exacte (D-163) |
| `docs/prd.md`, « Si l'adresse n'a pas de compte… » | Commence par « Avec Google seulement : ». Ajouter : sans lui, une adresse est refusée, avec la même réponse pour toutes |
| `docs/prd.md`, « On invite une personne par… » | Même précision. Ajouter : si des lignes sont ignorées et que l'aperçu n'a pas été vu, l'app le montre avant d'envoyer |
| `docs/prd.md`, CA-40 | « Avec Google seulement : » après le numéro. Garder `**CA-40** · ` : un script le lit |
| `docs/prd.md`, CA-43 | Une liste de 28 pseudonymes. Puis : avec Google seulement, la liste peut contenir des adresses, sans que l'aperçu dise si elles ont un compte ; sans lui, une adresse est une ligne non reconnue |
| `docs/architecture.md`, § 7, « Adresse e-mail » | `share_by_address`, tiré de `AUTH_MODE` ; `share_needs_pseudonym` avant toute lecture d'une personne ; les anciennes invitations s'effacent seules |
| `docs/architecture.md`, risque « Savoir si une adresse a un compte » | Sans Google, une adresse est refusée avant d'être cherchée |
| `docs/architecture.md`, RGPD | « recevoir un partage » et « Adresse d'une personne invitée sans compte » : avec Google seulement |
| `docs/deployment.md` | Après « Ne pas définir `APP_ENV` ni `AUTH_MODE` » : en ligne, on ne partage que par pseudonyme (D-163). « À vérifier une fois en ligne » : partager avec une adresse est refusé |
| `docs/stories.md`, « Lire l'état des stories » | s52 livrée, si elle est fusionnée. s50 reste la dernière attendue. Ne pas cocher les critères : ceux de s46 à s49 ne le sont pas non plus |
| `docs/decisions/` | Rien. D-62, D-63, D-64, D-88 et D-116 citent déjà D-163 |
| `AGENTS.local.md`, `docs/storyboards.html` | Rien. Le premier dit déjà D-163 ; le second montre la cible avec Google |

## Run interdicts

- **Ne pas modifier les tests gelés** de s46 à s49 et de s52, listés dans `docs/tests/`. Leur diff reste vide. Aucun n'a besoin de changer.
- **Aucun test existant ne change**, gelé ou non : ceux qui partagent par adresse tournent sur le faux Google et prouvent AC5. Dans un fichier existant, on ajoute seulement (`messages.test.ts`).
- Ne rien retirer du code des invitations par adresse (`store/access.py`, `store/groups.py`, `services/notifications.py`) : leur diff reste vide.
- `domain/accounts.py` ne change pas.
- Pas de `find_by_email`, ni aucune lecture d'une personne, avant le refus.
- « Pseudonyme ou e-mail » et le texte français d'`inviteesHint` ne changent pas.
- Pas de migration, de paquet, de réglage. `openapi.json` et `schema.ts` viennent de `make contract`.
- Ne lire ni copier aucun `.env` ; seul `.env.example` se modifie. Dépôt public : adresses en `example.com` seulement.

## The point everything turns on

**Sans Google, une adresse est refusée avant que l'app cherche à qui elle est, par une seule règle, aux deux portes.**

Où ce plan peut se tromper :
- **Le refus placé trop bas.** Après `share_with_self`, ma propre adresse répondrait autrement. Dans `else`, une adresse avec compte serait déjà lue. À comparer avec AC3, qui essaie quatre adresses.
- **La liste corrigée après coup.** `_invite` filtrerait les adresses, mais l'aperçu les montrerait encore, ou dirait « doublon ». AC2 en écrit une deux fois.
- **L'envoi en deux temps qui envoie quand même**, ou qui n'envoie jamais. Le test du navigateur regarde l'API entre les deux appuis, pas seulement l'écran.

Limite acceptée : une adresse mal écrite dit « Aucune personne n'a ce pseudonyme », pas le conseil d'AC1. C'est le choix du design.

## Files touched

- API : `config.py`, `domain/groups/invitees.py`, `services/{sharing,groups}.py`, `routes/{instance,sharing,groups}.py`
- Site : `web/components/access/{access-panel,share-form}.tsx`, `web/components/groups/invitees-form.tsx`, `web/app/groups/new/page.tsx`, `web/app/groups/[id]/page.tsx`, `web/lib/api/{refusal.ts,openapi.json,schema.ts}`, `web/messages/{fr,en}.json`
- Tests : les fichiers des deux tableaux
- Configuration et documents : `.env.example`, `docs/{prd,architecture,deployment,stories}.md`

## Acceptance tests

Services : `api/tests/services/test_no_email_sharing.py`. Routes : `api/tests/routes/test_no_email_sharing_routes.py`. Base réelle. Le mode sans Google : `replace(context, settings=make_settings(auth_mode="password", …))` pour un service, `make_client(auth_mode="password")` pour une route, sur la même base.

| Criterion | Test (file › name) | Layer |
|---|---|---|
| AC1 | `test_no_email_sharing.py` › `test_ac1_an_address_is_refused_for_a_deck_a_card_and_a_folder` | service |
| AC2 | `test_no_email_sharing.py` › `test_ac2_only_the_pseudonyms_of_a_list_are_invited` | service |
| AC3 | `test_no_email_sharing_routes.py` › `test_ac3_every_address_gets_the_same_answer` | route |
| AC4 | `UI check` : cinq pages, deux langues, stack en `AUTH_MODE=password` (tâche 8) | navigateur |
| AC5 | `test_no_email_sharing_routes.py` › `test_ac5_the_fake_google_still_shares_with_an_address` | route |

Ce qu'ils doivent contenir pour ne pas être creux :
- **AC1** : une ancienne invitation faite avec le faux Google, puis le mode change. Pour un deck, une carte, une étiquette personnelle et un dossier déjà partagé : `share_needs_pseudonym`, et `read_all` rend la même base qu'avant, ancienne invitation comprise. Ensuite, le même partage avec un pseudonyme est accepté.
- **AC2** : un pseudonyme avec et sans `@`, un doublon, une adresse sans compte écrite deux fois avec d'autres majuscules, une adresse avec compte Google, la mienne. Aperçu : chaque adresse `unknown`, `to_invite` ne compte que les pseudonymes. `create_group` **sans aperçu avant**, puis `invite` : seuls les pseudonymes attendent, `sent` les compte seuls. L'adresse sans compte n'est nulle part dans la base (`places_of`), et la personne dont l'adresse a un compte n'a rien reçu.
- **AC3** : quatre adresses, celle d'un compte Google (créé par `join`, faux Google, même base), celle d'un compte à mot de passe, celle de personne et la mienne. Partage : un seul couple statut, corps et en-têtes, **égal à** 422 et `share_needs_pseudonym`. Aperçu : même ligne, même `to_invite`. Invitation : même `{"sent": 0}`. Sans l'égalité, le test comparerait des réponses qui pourraient toutes être fausses.
- **AC5** : `share_by_address` est vrai. Un deck et un groupe donnés à une adresse sans compte ; l'aperçu dit `address`. La personne s'inscrit par le faux Google avec cette adresse : elle ouvre le deck et trouve l'invitation. Rouge avant le code, par le champ absent.

## Test strategy

Quatre tests d'acceptation et cinq de plus, soit **9 sur 25** : quatre dans les services, trois dans les routes, un pour les textes du site, un dans le navigateur.

| Règle | Fichier | Couche |
|---|---|---|
| **Saisies.** Chaque ligne du tableau « Ce qui est une adresse » donne le refus et la ligne annoncés ; rien n'est gardé | `services/test_share_addresses.py` | service |
| **Droits.** Avec une adresse : sans compte, 401 ; lecture seule, `right_too_low` ; deck inconnu, 404. Jamais `share_needs_pseudonym` | `services/test_share_addresses.py` | service |
| **Modes.** `share_by_address` vrai avec `google` et `mock`, faux avec `password` et `off` | `routes/test_share_addresses.py` | route |
| **Textes.** Dans les deux langues, les textes d'`Access`, `Folders`, `Groups`, `GroupLinks`, `ReadingLinks` et `Transfer`, plus `person_unknown` et `share_needs_pseudonym`, qui parlent d'e-mail ou d'adresse sont exactement les six permis : `Access.to`, `.shared`, `.onlyYou`, `.cancelWarning`, `Groups.inviteesHint`, `.lines.address` | `web/messages/messages.test.ts` | site |
| **Envoi en deux temps.** Créer un groupe avec un pseudonyme et une ligne fausse, sans aperçu : le message s'affiche et `GET /api/groups` est vide. Modifier la liste, appuyer : encore rien. Appuyer de nouveau : le groupe existe, avec une seule invitation | `e2e/tests/invitees.spec.ts`, `@CA-43` | navigateur |

- Le test « textes » ne prouve pas que l'écran choisit le bon : c'est le `UI check`. Il empêche qu'un texte de plus parle d'adresse sans qu'on le voie.
- Le test du navigateur vaut dans les deux modes : il tourne donc sur la stack habituelle, avec le faux Google.
- **Pas de test de composant** : `node --test` n'affiche pas de composant ici, et la seule logique, l'envoi en deux temps, est vue dans le navigateur.
- **Écarté pour AC4** : un test du navigateur qui se saute sur le faux Google, car il serait toujours vert ; une seconde stack dans la CI, coûteuse pour deux libellés.
- **Une fois, à la fin de l'exécution** : `make check`. Pas de `make test-stack` : `.env.example` ne gagne qu'un commentaire. `make test-turso` est laissé à la CI : aucune requête ne change.
- **Au ship** : `make test-e2e` avec `"tests/invitees\.spec\.ts"`, `"tests/groups\.spec\.ts"` et `"tests/sharing\.spec\.ts"`. Les deux derniers ne changent pas, mais prouvent CA-43 et CA-40 à l'écran (AC5). Sans `tests/` devant, le filtre prend toute la suite.
- **Non vérifié ici** : un vrai lecteur d'écran, Safari et Firefox.

## Definition of Done

- Les cinq critères tenus, les quatre tests gelés non modifiés, ceux des stories d'avant non plus.
- `make check` vert et le `UI check` d'AC4 inscrits dans `docs/verif/s50-no-email-sharing.md`.
- Tous les états du design regardés, dans les deux modes et les deux langues.
- La PR dit : le contrat gagne un champ et un code ; `person_unknown` change dans tous les modes ; l'envoi en deux temps aussi ; retour en arrière sans effet sur la base.
- Revue passée. Fusion dans `dev` par une personne.
