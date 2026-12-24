---
validated: yes
---
# Plan — Story s52-admin-own-reports

Branch: `feature/s52-admin-own-reports`
Research: `docs/research/s52-admin-own-reports.md` — à lire d'abord ; ce plan ne la répète pas.
Design : `docs/designs/s52-admin-own-reports/design.md`, validé. Les chemins `api/…` courts partent de `api/src/learning_app_api/`. Lignes relues sur `6057f61`.

## Target story

Un administrateur voit et traite aussi les signalements des decks qu'il a créés, ou dont il a transmis le rôle de créateur. Pour tous les autres, D-73 ne change pas. Critères AC1 à AC5 : `docs/stories.md`, s52. Décisions : D-162 (remplace D-151, change D-73), D-161.

**Déjà répondu par la personne** : le texte français du formulaire ; un administrateur nommé plus tard voit aussi les anciens signalements ; aucune trace quand un administrateur traite un signalement de son propre deck.

## Décisions du plan

### Les refus : ce qui part, ce qui reste

| Où | Aujourd'hui | Après | Critère |
|---|---|---|---|
| `comment`, `services/reports.py:116-117` | Un administrateur ne répond pas sur son deck | **Part** : l'appel à `_not_on_my_deck` | AC1, AC3 |
| `set_state`, `:150` | Il ne change pas l'état | **Part** : même appel | AC1, AC3 |
| `remove_deck`, `:167` | Il ne retire pas son deck | **Part** : l'appel à `_not_mine` | AC2, AC3 |
| `allow_republish`, `:231` | Il n'autorise pas son retour | **Part** : même appel | AC2 |
| `all_reports`, `store/reports.py:45-59` | La liste cache ses decks | **Part** : `seen_by`, les deux `where`, le tri en Python, l'import `or_` | AC1, AC3 |
| `_not_on_my_deck` `:255`, `_not_mine` `:296` | — | **Supprimées**, avec l'import de `Deck` s'il ne sert plus | |
| `_admin`, `:248` | Refuse qui n'est pas administrateur, en 403 | **Reste**, en première ligne de `list_reports`, `set_state`, `remove_deck`, `list_removals` et `allow_republish`, même là où son résultat ne sert plus | AC4 |
| `comment`, `:114` | Ni l'auteur, ni administrateur : `report_not_found`, comme un signalement qui n'existe pas | **Reste**, au caractère près | AC4 |
| `report_deck`, `:94` | On ne signale pas son propre deck | **Reste** | |
| `read_removal`, `:192` | Qui gère le deck lit le motif, jamais le signalement | **Reste** | AC4 |
| `contest`, `:202` ; `publish`, `services/catalog.py:74` | Contester une fois ; republier demande un accord | **Restent**, administrateur compris : il donne l'accord dans la modération, puis republie. `may_publish` (`:235`) n'est appelée nulle part, depuis avant cette story : on n'y touche pas | AC2 |

`by_admin=report.reporter_id != me.id` (`:119`) ne change pas : l'auteur d'un signalement parle comme auteur, même s'il est administrateur.

### Notifications

| Qui | Cas | Choix |
|---|---|---|
| L'administrateur qui retire son propre deck | `catalog_removed` | **Pas envoyée** : il vient de le faire. Les destinataires deviennent `{deck.creator_id} - {admin.id}` |
| Le créateur, quand c'est quelqu'un d'autre | `catalog_removed` | Inchangée, toujours avec `actor=None`. Ne **pas** passer `actor=admin.id` pour obtenir l'exclusion : la notification dirait alors qui a retiré le deck |
| Le nouveau créateur, si l'administrateur lui a transmis le deck | `catalog_removed` | Envoyée : c'est lui le créateur |
| La personne qui a signalé | `report_updated`, `report_answered` | Inchangées, sans auteur. Rien ne lui dit que son signalement a été traité par le créateur : cela dirait qui est administrateur |
| Le créateur, à propos d'un signalement | — | Toujours rien : ni notification, ni nombre, ni marque |

### Données, contrat, réglages

| Sujet | Choix | Pourquoi |
|---|---|---|
| `deck_creator_id`, `former_creator_ids` | **Toujours écrites** par `add_report` et `follow_creator`, plus jamais lues. Un commentaire le dit dans `store/tables.py` et `store/reports.py` | La version précédente s'en sert si on y revient (D-145). Les retirer sera un travail à part |
| Migration | Aucune. 0025 et 0026 ne bougent pas, commentaires compris | Une migration fusionnée ne se modifie plus |
| Contrat d'API | Aucun changement : `make contract` ne doit rien modifier | `reporter` est déjà donné à la modération, et vide dans « Mes signalements » |
| Réglage | Aucun | D-162 vaut pour toutes les instances. Un interrupteur rendrait le texte du formulaire faux sur certaines |
| Décision | Aucun nouvel ADR ; la prochaine reste la 167 | D-162 dit déjà tout. D-73 et D-151 la citent déjà : leurs fichiers ne changent pas |

### Site

| Sujet | Choix |
|---|---|
| Étiquette d'un commentaire (`web/components/reports/report-card.tsx:46`) | Réponse d'un administrateur : « Administrateur », inchangé. Commentaire de la personne qui a signalé : `@{report.reporter}` quand l'API le donne (modération), sinon « Vous » (« Mes signalements »). Même écriture qu'en `:35`. Pas de nouvelle clé de texte |
| `Reports.private`, français | « Les administrateurs de l'instance voient votre pseudonyme et ce que vous écrivez, même si le deck est à l'un d'eux. Personne d'autre ne les voit. » |
| `Reports.private`, anglais | "The administrators of the instance see your **username** and what you write, even if the deck belongs to one of them. No one else does." |

**« username », et non « pseudonym »** : le champ où la personne choisit ce nom s'appelle « Username » (`en.json:447`), comme les erreurs, la connexion et le profil. Ce plan corrige sur ce mot le texte anglais du design. Six autres textes disent encore « pseudonym » (`:821`, `:826`, `:851`, `:931`, `:961`, `:1042`) : hors périmètre, à signaler.

## Tasks (ordered)

1. [x] **Tests d'acceptation.** AC1 à AC4, dans deux nouveaux fichiers. Aucun squelette : toutes les fonctions existent. AC1, AC2 et AC3 échouent sur leur assertion. AC4 est vert dès le départ : voir « AC4, déjà tenu ». Les faire relire, puis les commiter seuls : `test(s52-admin-own-reports): acceptance tests`.
2. [x] **Retirer les refus.** `services/reports.py`, `store/reports.py`, d'après la première table. Dans le même geste, les cinq tests de `test_reports.py` qui vérifient l'inverse (« Tests existants à changer »), et les commentaires devenus faux : `services/reports.py:1-3`, `routes/reports.py:1-2`, `store/reports.py:46` et `:115`, `store/tables.py:141`, `:672`, `:683` et `:688`. → AC1, AC2, AC3, AC4, et les tests « deck effacé » et « colonnes »
3. [x] **Ne pas se prévenir soi-même.** `remove_deck`, `:178-186`. → test « notifications »
4. [x] **Site.** L'étiquette et le texte, dans les deux langues. `UI check` ci-dessous, `pnpm --dir web lint`. → AC5
5. [x] **Navigateur et documents.** `e2e/tests/moderation.spec.ts` (`:30` et `:53`), puis les documents ci-dessous.

`UI check` de la tâche 4, dans un navigateur, en français et en anglais, dans les six thèmes, à 320 et 375 px :
- **Signaler** (`/decks/[id]/report`) : le nouveau texte en tête, avant les champs, entier et lisible.
- **Modération** (`/moderation`), avec un administrateur qui a créé le deck signalé : le pseudonyme au-dessus du commentaire reçu, « Administrateur » au-dessus de la réponse. Essayer un pseudonyme long, un signalement sans commentaire, et un deck effacé (nom sans lien, pas de retrait).
- **Mes signalements** (`/me/reports`) : toujours « Vous ».

### Les documents

| Fichier | Changement |
|---|---|
| `docs/prd.md:208` | « Le créateur du deck ne sait jamais qui a signalé, sauf s'il est administrateur de l'instance : le formulaire le dit avant l'envoi. » |
| `docs/prd.md:310`, CA-50 | « … reçoit le motif, sans savoir que c'est moi, sauf s'il est administrateur, et ne peut pas… » |
| `docs/prd.md:311`, CA-51 | « … l'administrateur le voit, pas le créateur du deck, sauf s'il est administrateur. » |
| `docs/architecture.md:290`, « Administrateurs » | Ajouter D-162 : un administrateur traite aussi les signalements de ses propres decks. Pour les autres créateurs, le seul contrôle est `is_admin`. Les deux colonnes restent écrites pour la version précédente. Risque accepté : il est juge de ses decks, sans trace |
| `docs/deployment.md:36` | Le point ouvert « Story s52 » disparaît. Les autres points restent |
| `docs/stories.md:11-12` | « s46 à s49 sont livrées ». « s50 à s53 restent à faire […] s50 et s52 passent en premier » |
| `docs/storyboards.html:676` | La note de l'écran « Signaler » reprend le nouveau texte |
| `AGENTS.local.md:255`, et la même ligne dans `AGENTS.md:533` | « … le créateur du deck ne doit jamais pouvoir l'identifier, ni lire son texte, API comprise (D-73), sauf s'il est administrateur de l'instance (D-162). » **Seulement avec l'accord de la personne** : ce sont les consignes des agents. Sans accord, ne pas y toucher, et le dire dans la PR |

`AGENTS.md` est assemblé par `install.sh`, qui n'est pas dans le dépôt. La même ligne dans les deux fichiers donne le même résultat ; les changements précédents ont été faits ainsi.

## Run interdicts

- **Ne pas modifier les tests gelés.** Aucun n'a besoin de changer. s46 : `api/tests/test_password_mode.py`, `routes/test_password_routes.py`, `services/test_passwords.py`, `whole_database.py`. s47 : `services/test_change_password.py`, `routes/test_change_password_routes.py`. s48 : `services/test_recovery_codes.py`, `routes/test_recovery_routes.py`. s49 : `test_install_code.py`, `services/test_first_admin.py`, `routes/test_first_admin_routes.py`. Ni leurs fichiers dans `docs/tests/`. Leur diff reste vide.
- `api/tests/routes/test_reports.py` et les tests `:44`, `:66`, `:91`, `:114` et `:128` de `services/test_reports.py` ne changent pas : ils tiennent D-73.
- `services/transfers.py`, `services/administrators.py`, `store/migrations/`, `web/lib/api/openapi.json` et `schema.ts` : diff vide.
- Aucun nouveau paquet, réglage, champ d'API, notification ou clé de texte.
- Rien à l'écran ne dit qu'un deck est à un administrateur, ni que le signalement a été traité par le créateur.
- Pas d'historique, de marque « Votre deck » ni de nom de l'administrateur qui décide. Ni nomination ni retrait d'administrateurs : c'est s51.
- Aucun autre test du navigateur ne saisit le code d'installation : il ne sert qu'une fois par stack.
- Ne fermer aucune issue. Ne lire ni copier aucun `.env`.
- Un test d'acceptation gelé qui semble faux arrête le travail.

## The point everything turns on

**Après cette story, D-73 ne tient plus qu'à deux lignes : `_admin` (`:248`), et le refus de `comment` (`:114`).** Avant, un second refus visait les créateurs. Il ne protégeait que des administrateurs, mais personne ne remarquera si l'une des deux lignes restantes part avec lui.

Où ce plan peut se tromper :
- **Retirer un `_admin` dont le résultat ne sert plus.** Dans `list_reports`, `set_state` et `allow_republish`, `admin` devient inutilisé et un outil proposera d'ôter la ligne. L'appel reste, sans variable. À comparer à `list_removals`, qui l'écrit déjà ainsi.
- **Fondre les deux conditions de `comment` en une.** Le créateur ordinaire doit recevoir la même réponse que pour un signalement qui n'existe pas.
- **Exclure l'administrateur de `catalog_removed` par `actor`.** Le test des notifications regarde l'auteur affiché, pas seulement le destinataire.

Risque accepté (D-162) : un administrateur est juge de ses propres decks et sait qui les a signalés. Rien ne garde la trace de sa décision.

## Files touched

- API : `services/reports.py`, `store/reports.py` ; commentaires seulement dans `routes/reports.py` et `store/tables.py`
- Site : `web/components/reports/report-card.tsx`, `web/messages/{fr,en}.json`
- Tests : `api/tests/services/test_admin_own_reports.py` et `api/tests/routes/test_admin_own_reports_routes.py` (nouveaux), `api/tests/services/test_reports.py`, `e2e/tests/moderation.spec.ts`, `docs/tests/s52-admin-own-reports.md`
- Documents : `docs/{prd,architecture,deployment,stories}.md`, `docs/storyboards.html`, et `AGENTS.local.md` avec `AGENTS.md` si la personne est d'accord

## Acceptance tests

Services : `api/tests/services/test_admin_own_reports.py`. Routes : `api/tests/routes/test_admin_own_reports_routes.py`. Base réelle, comme les tests voisins.

| Criterion | Test (file › name) | Layer |
|---|---|---|
| AC1 | `test_admin_own_reports.py` › `test_ac1_an_administrator_handles_the_reports_on_a_deck_they_created` | service |
| AC2 | `test_admin_own_reports.py` › `test_ac2_an_administrator_removes_their_own_deck_and_allows_it_back` | service |
| AC3 | `test_admin_own_reports.py` › `test_ac3_an_administrator_handles_the_reports_on_a_deck_they_handed_over` | service |
| AC4 | `test_admin_own_reports_routes.py` › `test_ac4_neither_the_creator_nor_a_former_one_learns_who_reported_nor_what` | route |
| AC5 | `UI check` : l'écran « Signaler », en français et en anglais (tâche 4) | écran |

Ce qu'ils doivent contenir pour ne pas être creux :
- **AC1** : **un seul** administrateur dans l'instance, créateur du deck. Il voit le pseudonyme, le texte et le commentaire. Il répond, prend en charge, puis garde le deck. La personne qui a signalé retrouve la réponse et la décision dans « Mes signalements ».
- **AC2** : un signalement ouvert. Après le retrait : signalement traité, décision « retiré », deck absent du catalogue. Republier est refusé (`republish_needs_admin`), **puis** accepté après l'accord. Sans ce refus au milieu, l'accord ne prouverait rien.
- **AC3** : deux signalements, un envoyé **avant** la transmission et un **après**. L'ancien créateur, administrateur, voit les deux. Il répond, traite l'un, puis retire le deck et autorise son retour. Le nouveau créateur n'est pas administrateur.
- **AC1 à AC3, rouges sur une assertion** : les refus d'aujourd'hui sont des exceptions. Passer par `outcome` (`tests/services/test_passwords.py`), qui les renvoie comme valeur, pour comparer au lieu de planter.
- **AC4** : créateur **et ancien créateur**, aucun des deux administrateur. L'ancien reste propriétaire du deck : il lit donc le motif du retrait. Le signalement est envoyé avant la transmission, commenté, puis reçoit une réponse et finit par un retrait. Pour chacun des deux :
  - `/api/moderation/reports` et `/removals` en 403 ;
  - commenter donne le même statut et le même corps qu'un signalement inventé ;
  - `/api/me/reports` est vide ;
  - ni le pseudonyme, ni l'adresse, ni le texte, ni le commentaire, ni la réponse de l'administrateur dans `/api/notifications`, `/api/decks/{id}`, `/api/decks/{id}/removal` et `/api/me/export`, avant et après le retrait ;
  - **témoins** : l'administrateur, lui, lit tout cela au même moment, et les deux personnes lisent bien le motif. Le pseudonyme de la personne qui signale est assez rare pour ne se trouver nulle part par hasard.

### AC4, déjà tenu

AC4 dit ce qui ne doit **pas** changer : son test est vert avant tout code. Un test jamais vu rouge ne prouve rien. Pendant la tâche 1, dans une copie jetable hors du dépôt, sans aucun `.env`, on casse une ligne à la fois :

| Ligne cassée | AC4 doit devenir rouge sur |
|---|---|
| `_admin` ne refuse plus personne | la liste de la modération |
| `comment` ne vérifie plus qui écrit (`:114`) | le commentaire, accepté au lieu de `report_not_found`, **une fois la tâche 2 faite**. Sur le code d'avant, AC4 reste vert : `_not_on_my_deck` refuse aussi les créateurs, avec la même réponse. À essayer sur une copie où la première table est déjà appliquée |
| `_removal` met le texte du signalement dans le motif | la recherche du texte dans les réponses |

Le résultat va dans `docs/tests/s52-admin-own-reports.md`. La relecture des tests le vérifie avant le gel. AC4 ne refait pas la matrice des refus, qui est dans AC7 de s49.

## Test strategy

Trois tests de plus dans `services/test_reports.py`, soit **7 sur 25** : 3 au niveau du service et 1 au niveau de la route pour les critères, puis 3 au niveau du service.

| Règle | Test |
|---|---|
| **Deck effacé** : un administrateur reçoit le rôle de créateur, efface le deck, voit encore le signalement (`deck_id` vide), y répond et le traite | Remplace `:161` et `:177` |
| **Notifications** : pas de `catalog_removed` pour l'administrateur qui retire son deck, mais la personne qui a signalé est prévenue. Sur un deck qu'il a transmis, le nouveau créateur la reçoit, sans auteur | Nouveau |
| **Colonnes** : après une transmission, `deck_creator_id` et `former_creator_ids` du signalement suivent encore. Lues dans la base, car plus aucun service ne les lit | Nouveau. Seul test qui échoue si `follow_creator` cesse d'écrire |

**Tests existants à changer.** Aucun n'est gelé. Cinq fonctions, sept cas, dans `api/tests/services/test_reports.py` :

| Test | Vérifiait | Nouvelle assertion | Où |
|---|---|---|---|
| `:141` `…never_sees_the_reports_on_a_deck_they_created` | Liste vide, `report_not_found` | Il voit qui, le texte, les commentaires ; il répond et traite | AC1 ; l'ancien part |
| `:161` `once_the_deck_is_deleted_…` | Pareil, deck effacé | Il voit et traite, `deck_id` vide | Test « deck effacé » |
| `:177` `the_report_follows_the_role_of_creator` | Pareil, rôle reçu | Il voit et traite, deck effacé compris | Test « deck effacé » |
| `:195` `…handed_over_keeps_its_reports_from_all…`, avant et après | Pareil, rôle transmis | Il voit et traite les signalements d'avant et d'après | AC3 ; l'ancien part |
| `:228` `…never_moderates_a_deck_they_created`, transmis ou non | `Forbidden` au retrait et au retour | Retrait et retour acceptés | AC2 et AC3 ; l'ancien part |

Et `e2e/tests/moderation.spec.ts`, non gelé, **sans scénario de plus** :
- `:30` : le texte attendu devient « même si le deck est à l'un d'eux » ;
- `:53` : **piège**. `getByText("@…")` trouvera le pseudonyme deux fois, dans l'en-tête et au-dessus du commentaire, et Playwright refuse deux résultats. Ajouter `{ exact: true }` : il ne reste que l'étiquette du commentaire, donc le test vérifie aussi le changement ;
- le reste du scénario tient D-73 dans le navigateur, et ne change pas.

- **Pas de test de composant** : l'étiquette ne casse aucun parcours si elle est fausse, donc les trois conditions ne sont pas remplies.
- **Une fois, à la fin de l'exécution** : `make check`, puis `make test-turso`, car une requête change. `make contract` ne modifie rien. Pas de `make test-stack` : ni Docker, ni configuration, ni en-tête.
- **Au ship** : `make test-e2e` avec le filtre `"tests/moderation\.spec\.ts"`. Pas de build à part : aucune route ne change, et `make check` construit déjà.
- **À la revue** : neutraliser `_admin`, sur `test_admin_own_reports_routes.py`.
- **Non vérifié ici** : aucun écran n'a été ouvert, aucun test lancé. Les obligations du DSA pour un administrateur juge de son propre contenu restent à vérifier avant la production (D-73, `docs/architecture.md:340`).

## Issues

Vérifiées une par une. À fermer par la personne après la fusion, **en citant D-162** : elles ne sont pas « corrigées », la règle a changé. Laissées ouvertes, elles feraient remettre les refus.

| Issue | Demandait | Après s52 |
|---|---|---|
| #27 | L'administrateur créateur ne voit pas qui a signalé | Inversé : AC1, AC2 |
| #33 | Pareil, une fois le deck effacé | Inversé : test « deck effacé » |
| #37 | Le refus suit le rôle de créateur transmis | Inversé : AC3 et test « deck effacé » |
| #54 | Pareil, pour tous les créateurs successifs | Inversé pour un administrateur : AC3. Tenu pour les autres, ancien créateur compris : AC4 |

## Definition of Done

- Les cinq critères tenus. Les tests gelés de s52 non modifiés, ceux de s46 à s49 non plus.
- `make check` et `make test-turso` verts, inscrits dans `docs/verif/s52-admin-own-reports.md`.
- `grep -rnE "seen_by=|_not_mine|_not_on_my_deck|D-151" api/src api/tests` ne montre plus que les migrations 0025 et 0026, et `tests/store/test_review.py:15`, dont le nom contient `is_not_mine` sans rapport avec la story.
- Les deux écrans regardés, et comparés au design.
- La PR dit : D-73 change pour les administrateurs seulement ; le risque accepté ; le retour en arrière (la version précédente cache de nouveau ces signalements, sans rien perdre) ; les quatre issues à fermer par la personne.
- Revue passée. Fusion dans `dev` par une personne. s52 fait partie de la première mise en ligne : sinon, des signalements auraient été envoyés sous l'ancienne promesse.
