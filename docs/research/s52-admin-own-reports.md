# Research — Story s52-admin-own-reports

Lu le 2026-12-23 sur `feature/s52-admin-own-reports`, et **relu le même jour sur `6057f61` (`origin/dev`), une fois s47, s48 et s49 fusionnées** : les lignes citées sont celles de cette base. Rien n'a été exécuté : le code a été lu, les tests n'ont pas été lancés. Les chemins `api/…` courts partent de `api/src/learning_app_api/`.

## The five structuring facts

1. **Le refus est à cinq endroits de l'API, et nulle part sur le site.** Quatre fonctions de `services/reports.py` (`comment:117`, `set_state:150`, `remove_deck:167`, `allow_republish:231`) et une requête, `all_reports` (`store/reports.py:45`). Le site montre ce que l'API donne : la modération marchera sans nouveau code.
2. **Rien d'autre ne protège le créateur ordinaire.** Une fois ces refus retirés, D-73 repose seulement sur `_admin` (`services/reports.py:248`) et sur la ligne 114 de `comment`. AC4 doit donc être prouvé, ancien créateur compris.
3. **Cinq tests, sept cas, vérifient l'inverse** (`api/tests/services/test_reports.py:141` à `:248`), plus `e2e/tests/moderation.spec.ts:30`. Aucun n'est gelé. Ils nomment leurs administrateurs par `administrator(context, pseudonym)` (`api/tests/services/conftest.py`), l'aide de s49.
4. **La modération attribue à l'administrateur les commentaires de la personne qui signale** : l'étiquette est « Vous » sur les deux écrans (`web/components/reports/report-card.tsx:46`). AC1 demande de voir « ses commentaires » : à corriger ici.
5. **Aucune migration, aucun réglage, aucun champ d'API.** La taille est petite ; le poids est dans la promesse faite aux personnes.

## Affirmations de la story à corriger

| La story dit | Le code montre | Conséquence |
|---|---|---|
| « Je vois le signalement » | Personne n'est prévenu d'un nouveau signalement : aucune notification ne va aux administrateurs (`domain/notifications/kinds.py:54`). Il faut ouvrir la modération | Aucun critère ne le demande. Signalé en « Hors périmètre » |
| AC1 : voir « ses commentaires » | Ils s'affichent, sous « Vous » | Étiquette à changer dans la carte |
| Les colonnes « ne servent plus à ce refus » | Vrai, mais `add_report` (`store/reports.py:20`) et `follow_creator` (`store/reports.py:114`, appelé par `services/transfers.py:170`) continuent de les écrire | Le plan les garde |
| AC2 : le retrait est « accepté » | Oui, mais l'app préviendrait alors l'administrateur de son propre retrait : `actor=None` (`services/reports.py:182`) empêche `notify` de l'écarter | Voir « Réglé ici » |
| Code à changer : trois fonctions et `all_reports` | Il manque `comment`, `set_state`, `remove_deck`, `allow_republish`, l'étiquette, et des commentaires de code qui citent D-151 | Liste complète ci-dessous |

Le reste est exact : noms, `seen_by`, texte du formulaire, test e2e.

## Target story

L'administrateur voit et traite aussi les signalements des decks qu'il a créés, ou dont il a transmis le rôle. Pour les autres, D-73 ne change pas. Le formulaire le dit avant l'envoi. Sources : i001, D-162 (remplace D-151, change D-73), D-161. Dépend de s25 et de s49, toutes deux livrées.

Relecture du découpage : `Stories ready: yes` (`docs/reviews/stories.md`).

| Critère | Aujourd'hui |
|---|---|
| AC1 | Refusé : liste vide, puis `report_not_found` |
| AC2 | Refusé : `Forbidden`, dans les deux sens |
| AC3 | Refusé, avant et après la transmission, deck effacé compris |
| AC4 | Tenu et testé (`test_reports.py:66`, `routes/test_reports.py:5`) ; pas testé pour un ancien créateur qui n'est pas administrateur |
| AC5 | Le texte dit l'inverse (`Reports.private`, `web/messages/fr.json:977` et `en.json:977`) |

## Current state of the code

**Ce que D-162 inverse, règle par règle**

| Règle d'aujourd'hui | Où | Test qui la vérifie | Devient |
|---|---|---|---|
| Ne pas voir les signalements de mon deck | `all_reports(seen_by=…)`, `store/reports.py:45` ; `list_reports`, `services/reports.py:132` | `test_reports.py:141` | Je les vois : pseudonyme, texte, commentaires |
| Ne pas y répondre ni changer l'état | `_not_on_my_deck`, `:255`, appelé en `:117` et `:150` | `:141` | Je réponds et je traite |
| Même chose, deck effacé | `deck_creator_id`, `store/tables.py:685` | `:161` | Je vois et je traite |
| Même chose, si je reçois le rôle de créateur | `follow_creator`, `store/reports.py:114` | `:177` | Je vois et je traite |
| Même chose, si j'ai transmis le rôle, avant ou après le signalement | `former_creator_ids`, `store/tables.py:142` et `:689` | `:195` (2 cas) | Je vois et je traite (AC3) |
| Ne pas retirer mon deck, ni autoriser son retour | `_not_mine`, `services/reports.py:296`, appelé en `:167` et `:231` | `:228` (2 cas) | Accepté (AC2) |
| « Ne saura jamais que c'est vous » | `Reports.private`, affiché par `web/components/reports/report-actions.tsx:67` | `e2e/tests/moderation.spec.ts:30` | Nouveau texte (AC5) |

**Par où un signalement atteint quelqu'un**

| Chemin | Qui voit quoi | Avec s52 |
|---|---|---|
| Liste de la modération (`GET /moderation/reports`) | Administrateurs : pseudonyme, texte, commentaires | Leurs propres decks en plus |
| Decks retirés (`GET /moderation/removals`) | Administrateurs : motif et contestation, **déjà pour leurs propres decks** | Rien |
| « Mes signalements » | La personne qui a signalé ; `reporter` y est vide | Rien |
| Notifications `report_updated`, `report_answered` | La personne qui a signalé ; ni auteur, ni texte | Rien |
| Notification `catalog_removed` | Le créateur : nom du deck ; il ouvre le deck pour le motif | Pas envoyée à soi-même |
| Notification `deck_private` | Ceux qui avaient ajouté le deck ; rien sur le signalement | Rien |
| Page du deck (`GET /decks/{id}/removal`) | Qui gère le deck : motif, jamais le signalement | Rien |
| « Mes decks », catalogue, fiche publique | Rien : ni nombre, ni marque de signalement | Rien |
| Export de mes données (`services/exports.py:108`) | Seulement les signalements que j'ai envoyés | Rien : ceux reçus sur mes decks n'y vont pas |
| Contester, republier (`contest:202`, `may_publish:235`, `services/catalog.py`) | Aucun lien avec l'auteur du signalement | L'administrateur autorise son propre deck ; l'accord reste un geste à part |
| Deck transmis, ou reçu en succession (`services/transfers.py:170`) | Les refus suivent le rôle | Plus de refus pour un administrateur |
| Compte effacé, auteur du signalement | Ses signalements et leurs commentaires partent avec lui (`CASCADE`, `store/account_deletions.py`) | Rien |
| Compte effacé, créateur | Le signalement reste ; `deck_creator_id` se vide | Rien |

Un signalement traité est effacé après `REPORT_DAYS` (365 par défaut) ; un signalement ouvert reste.

## Anchor points

| Quoi | Où |
|---|---|
| Retirer les refus | `services/reports.py` : `:116`-`:117`, `:132`, `:150`, `:167`, `:231` ; supprimer `_not_on_my_deck` et `_not_mine` |
| Retirer le filtre | `all_reports`, `store/reports.py:45` ; l'import `or_` devient inutile |
| Ne pas se prévenir soi-même | `remove_deck`, `services/reports.py:178` |
| Textes | `Reports.private` dans `web/messages/{fr,en}.json`, et l'étiquette des commentaires |
| Étiquette du commentaire | `web/components/reports/report-card.tsx:46` |
| Commentaires de code devenus faux | `services/reports.py:1`, `routes/reports.py:1`, `store/tables.py:141`, `:672`, `:683`, `store/reports.py:46`, `:115`. Ceux des migrations 0025 et 0026 ne bougent pas |

**Documents, dans la même PR** : `docs/prd.md:208`, CA-50 et CA-51 (`:310`, `:311`) ; `AGENTS.local.md:255`, puis `AGENTS.md:533` par `install.sh` ; `docs/deployment.md:36` (le point ouvert « Story s52 » ; « Il en faut deux » n'y est plus) ; la note de l'écran « Signaler » dans `docs/storyboards.html:676`.

**Issues** : #27, #33, #37 et #54 sont encore ouvertes et demandent l'inverse de D-162. À fermer par la personne, en citant D-162 ; sinon, quelqu'un remettra les refus.

## Verified APIs / functions

- `is_admin(session, user) -> bool` (`services/administrators.py`) lit la base à chaque demande. `ADMIN_GOOGLE_IDS` n'existe plus. `read_profile` s'en sert aussi.
- `_admin(session, person) -> User` : lève `Forbidden`. Après s52, seul `remove_deck` se sert encore du résultat.
- `comment(…)` : l'auteur du signalement parle comme auteur, même s'il est administrateur (`by_admin`, `:119`). À garder.
- `report_deck` refuse son propre deck (`:94`) : on ne se signale pas soi-même. Inchangé.
- `remove_deck` ne marche que sur un deck encore public (`:165`).
- `notify(session, persons, kind, *, actor, target, now, **params)` : écarte `actor` des destinataires (`services/notifications.py`).
- `SentReportAnswer.reporter` (`routes/reports.py:72`) : rempli pour la modération, vide pour « Mes signalements ». La carte peut s'en servir pour choisir l'étiquette, sans nouveau champ.

## Traps & constraints

**Migration : non.** Les colonnes restent (D-145). **Réglage : aucun.** D-162 fixe la règle pour toutes les instances ; un interrupteur rendrait le texte du formulaire faux sur certaines.

**Droits**
- Garder `_admin` avant toute lecture : c'est la seule barrière qui reste.
- AC4 a trois personnes à essayer : le créateur, un ancien créateur, et un administrateur à qui le rôle a été retiré (possible avec s51). Aucune n'est administrateur au moment de la demande.
- Un commentaire du créateur ordinaire donne `report_not_found`, comme un signalement qui n'existe pas. À garder.

**Tests**
- À inverser : les cinq de la table. Avec D-162, un seul administrateur suffit dans chacun ; les seconds comptes (`other`, `second`) disparaissent.
- Regroupement possible : deck créé, deck reçu, deck transmis, deck effacé, en cas d'un même test.
- Ne changent pas : `test_reports.py:44`, `:66`, `:91`, `:114`, `:128`, et `routes/test_reports.py`.
- `e2e` : tous les tests partagent un seul administrateur (`signInAsAdmin`, `e2e/tests/app.ts:153`), qui saisit le code d'installation : il ne sert qu'une fois par stack, donc aucun autre test ne le saisit.
- **Piège, `e2e/tests/moderation.spec.ts:53`** : `getByText` cherche le pseudonyme de la personne qui signale. Avec la nouvelle étiquette, il apparaît deux fois, et Playwright refuse deux résultats.
- `messages.test.ts` compare les clés des deux langues : une clé ajoutée va dans les deux.

**Voisines** : s44 reprend le formulaire, donc le texte de s52. s51 ajoute d'autres administrateurs : voir la question 2 pour la personne.

**Hors périmètre, à signaler seulement**
- Un nouveau signalement ne prévient aucun administrateur.
- La page de modération ne montre que les signalements ouverts (`web/app/decks/data.ts:271`). Un commentaire ajouté après la décision n'y apparaît pas, et rien n'y rouvre un signalement, alors que D-73 le prévoit. L'API sait déjà faire les deux.

## Réglé ici

| Sujet | Choix | Source |
|---|---|---|
| Signalements envoyés sous l'ancienne promesse | Pas de règle spéciale : l'app n'est pas en ligne (`docs/deployment.md:11` ; `origin/main` n'a que le commit de départ). **Condition : s52 est dans la première PR de `dev` vers `main`.** Sinon, la question revient | En-tête « Se connecter sans Google », `docs/stories.md:1147` |
| Texte différent si le deck est à un administrateur | Non : il révélerait qui est administrateur | Note de la story |
| Dire à la personne que son signalement a été traité par le créateur | Non, même raison | Idem |
| Me prévenir de mon propre retrait | Non : `notify` écarte déjà l'auteur d'une action | `services/notifications.py`, `notify` |
| Contester mon propre retrait | Inchangé : inutile mais sans danger, et aucun critère n'en parle | D-73 |
| Republier sans accord, si je suis administrateur | Non : l'accord se donne dans la modération | AC2 |
| Signalement que j'ai envoyé, comme administrateur | Inchangé : je peux le traiter | D-162 ne le vise pas |

## Screens for the design phase

Aucun écran nouveau, donc aucune maquette. Trois écrans dérivés.

| Écran | Ce qui change | États |
|---|---|---|
| Signaler (`/decks/[id]/report`) | Le message en tête, en français et en anglais. Champs inchangés : motif, texte | Le même pour tous les decks ; erreur ; plus long, à vérifier à 320 px |
| Modération (`/moderation`) | L'étiquette des commentaires reçus : le pseudonyme au lieu de « Vous » | Avec et sans commentaire ; deck effacé (nom sans lien, pas de retrait) ; mon deck, sans marque sauf choix contraire (question 3) |
| Mon deck (`/decks/[id]`), retiré par moi | Rien | Motif affiché, « Contester » encore proposé, accord à donner dans la modération |

« Mes signalements » ne change pas.

## Questions for the person

**Répondu le 2026-12-23.** Les options ci-dessous restent pour mémoire.

- Q1 : Le texte du design, qui remplace l'option A ci-dessous.
- Q2 : Oui, il voit aussi les signalements d'avant sa nomination. La base ne garde pas de date de nomination.
- Q3 : Aucune trace.

**1. Quel texte sur le formulaire ?** C'est la promesse faite à qui signale.
- **A (recommandé)** : « Les administrateurs de l'instance voient votre pseudonyme, votre texte et vos commentaires, même si le deck est à l'un d'eux. La personne qui a créé le deck ne les voit pas, tant qu'elle n'est pas administrateur. »
- **B, plus court** : « Les administrateurs de l'instance voient votre pseudonyme et votre texte, même si le deck est à l'un d'eux. » Vrai, mais ne rassure plus les autres, qui restent protégés.
- **Changer plus tard** : facile pour le texte. Mais ce qui a été envoyé l'a été sous l'ancien.

**2. Une personne signalée devient administrateur plus tard (code d'installation de s49, ou s51). Voit-elle les anciens signalements de ses decks ?**
- **A, oui (recommandé)** : c'est D-162 à la lettre, et le texte A de la question 1 le dit. Rien à coder.
- **B, non** : seulement ceux envoyés après sa nomination. Un administrateur seul aurait de nouveau des signalements que personne ne traite.
- **Changer plus tard** : B demande la date de nomination, que la base devrait garder dès s49. Sans elle, le passé ne se retrouve pas.

**3. Garder une trace quand un administrateur juge son propre deck ?** Aujourd'hui, rien ne dit qui a décidé : ni en base, ni à l'écran.
- **A, non (recommandé)** : D-162 accepte qu'il soit juge de ses decks, et un seul administrateur n'aurait personne à qui le montrer.
- **B, une marque « Votre deck »** dans la modération : aide à ne pas se tromper. Un champ d'API de plus, pas de migration.
- **C, noter qui a décidé** : utile à plusieurs. Une migration, à faire plutôt avec s51.
- **Changer plus tard** : B, facile. C, facile aussi, mais les décisions déjà prises resteront sans auteur.

## Open questions

1. **`deck_creator_id` et `former_creator_ids` : réponse, oui, on continue de les écrire**, sans plus les lire. La version précédente s'en sert si on y revient (D-145). Les retirer sera un travail à part.
2. **Ce que s49 devait changer : relu, plus rien en attente.** Un compte en cours de suppression n'a pas accès à la modération (`auth/access.py`, `visitor`) : à garder.
3. **Obligations du DSA** sur un administrateur juge de son propre contenu : non vérifiées. D-73 prévoit cette vérification avant la production.

## Real complexity

**2, comme annoncé.** Surtout des lignes à retirer : quatre appels, deux fonctions, un filtre, un texte, une étiquette. J'estime 4 à 5 tâches et 6 à 8 tests, presque tous réécrits. Pas de migration, pas de champ d'API. Parcours complet quand même : ce sont des droits (`AGENTS.md`). Le choix 3C la ferait passer à 3.

## Split proposal

Sans objet.
