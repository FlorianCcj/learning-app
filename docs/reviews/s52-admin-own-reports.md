# Review — Story s52-admin-own-reports

> Fresh-context review. Each issue classified: critical / major / minor.
> Diff reviewed: `git diff origin/dev...HEAD` = `6057f6130e47ba864edc4451df67154aeda505c8...5bf049922ac171c9ebab10961030f795fb36e261`, la story entière.

Review status: complete
Reviewed head: 5bf049922ac171c9ebab10961030f795fb36e261
Review scope: story

## Fix history

| Attempt | Trigger | Before | After | Status | Duration / evidence |
| --- | --- | --- | --- | --- | --- |

Critical fixes used: 0 / 2
Major fixes used: 0 / 1
Fix action: none

## Plan compliance
- [x] Les cinq tâches sont dans le diff, rien en plus. Les quatre refus, le filtre de `all_reports`, `_not_on_my_deck` et `_not_mine` sont partis. `_admin` reste la première ligne de `list_reports`, `set_state`, `remove_deck`, `list_removals` et `allow_republish`. La condition de `comment` n'a pas changé d'un caractère.
- [x] Interdits, vérifiés un par un :

| Interdit | Constat |
| --- | --- |
| Tests gelés de s46 à s49, et leurs documents | Diff vide |
| `routes/test_reports.py`, et les cinq tests de `services/test_reports.py` qui tiennent D-73 | Inchangés |
| `services/transfers.py`, `services/administrators.py`, migrations, contrat et types du site | Diff vide |
| Paquet, réglage, champ d'API, notification ou clé de texte en plus | Aucun |
| Dire qu'un deck est à un administrateur, ou qui a traité le signalement | Rien de nouveau. Voir F2 pour ce qui existait déjà |
| Historique, marque « Votre deck », nom de qui décide | Aucun |
| Autre test du navigateur qui saisit le code d'installation | Aucun |
| `AGENTS.md`, `AGENTS.local.md` | Inchangés, volontairement : la personne n'a pas encore donné son accord. **À dire dans la PR** |
| Aucun `.env` | Respecté |

## Anti-hallucination
- [x] Références ouvertes : `is_admin`, `require_account`, `notify`, `opens`, `named`, `adders_of`, `follow_creator`, `find_removal`, `told`, `outcome`, `administrator`, `delete_now`, `SentReportAnswer.reporter`. Toutes existent, avec la bonne signature.
- [x] Aucune valeur plausible mais fausse. `reporter` n'est jamais vide dans la modération : effacer un compte efface aussi ses signalements. L'étiquette « Vous » ne peut donc pas y revenir.
- [x] `deck_creator_id` et `former_creator_ids` : écrites par `add_report` et `follow_creator`, et plus aucune règle ne les lit. Un retour à la version précédente cache de nouveau ces signalements, sans rien perdre.

## Rules compliance
- [x] Règles des zones `api`, `api-routes`, `api-services`, `api-store` et `web` respectées.
- [x] `docs/review-rules.md` : absent.
- [x] ADR 73, 145, 151, 161 et 162 : le code suit D-162 à la lettre. Aucun ADR ne manque.
- [x] Outils du profil seulement (Playwright).
- [x] Design : aucun composant ni token ajouté. Les deux textes sont mot pour mot ceux de `design.md`. « username » y est, comme le plan l'a corrigé.

## D-73 pour qui n'est pas administrateur

App lancée : le signalement est envoyé et commenté, le deck est transmis, puis retiré. Recherche du pseudonyme, de l'adresse, du texte, du commentaire et de la réponse de l'administrateur, avec des mots introuvables par hasard.

| Chemin | Nouveau créateur | Ancien créateur |
| --- | --- | --- |
| Signalements et retraits de la modération, par l'API | 403 | 403 (AC4) |
| Page `/moderation` | 404 | Non ouverte |
| Commenter le signalement | 404, comme un signalement inventé (AC4) | Idem |
| Notifications, export, mes signalements, deck, motif | Rien trouvé, avant et après le retrait | Rien trouvé (AC4) |
| Liste des decks, catalogue, cartes, publication, accès, « Moi », accueil | Rien trouvé ; aucun nombre ni marque de signalement | Par lecture : mêmes réponses |
| Notification du retrait | Sans auteur, avec le nom du deck seulement | Non envoyée |

Le journal d'écran de l'implémenteur note une fuite « Hors sujet » sur la page du deck. C'est une fausse alerte : ce texte de signalement est aussi le nom d'un motif, présent dans les textes de l'app. Avec un texte unique, rien n'apparaît.

## Retrait de son propre deck

| Personne | Ce qu'elle reçoit |
| --- | --- |
| L'administrateur créateur | Rien |
| Celle qui a signalé | Changement d'état, sans auteur. Rien ne dit que le créateur a décidé |
| Celles qui avaient ajouté le deck | La même notification que pour un retour en privé ordinaire : elle ne parle ni de signalement, ni de modération (F2) |
| Le nouveau créateur d'un deck transmis | Le retrait, sans auteur (F2 pour une exception ancienne) |

## Tests
- [x] `docs/verif/` ne contient que des relevés `.md`.
- [x] Relevé à jour : `git diff --quiet 7c8d1d1c… HEAD -- . ':(exclude)docs'`, code 0, statut `complete`, tous les codes à 0. Repris sans relancer : `make check` (1005 tests API, 69 site, types, build), `make test-turso` (1005), `moderation.spec.ts` (2). `ztp-gate` n'est pas installé : contrôles faits à la main.
- [x] Gel tenu : diff vide entre 75a9458 et HEAD sur les deux fichiers gelés.
- [x] Un test par critère, AC1 à AC4 ; AC5 est un `UI check`. 7 tests sur 25. Aucun test de composant, aucun scénario de navigateur de plus. Les deux lignes changées dans `moderation.spec.ts` sont justifiées par le plan.
- [x] Neutralisation, dans une copie hors du dépôt, sur les quatre fichiers concernés. Départ : 13 tests verts.

| Règle retirée ou changée | Rouges |
| --- | --- |
| **`_admin` ne refuse plus personne** (le point central) | 3 |
| **`comment` ouvert à tous**, puis au créateur seulement | 3, 3 |
| `_admin` ôté de `list_reports`, `set_state`, `remove_deck`, `list_removals`, `allow_republish` | 3, 2, 2, 3, 1 |
| Refus remis dans `comment` pour l'administrateur créateur | 2 |
| L'administrateur est prévenu de son propre retrait | 1 |
| La notification du retrait nomme l'administrateur | 1 |
| Texte du signalement dans le motif | 4 |
| `set_state`, puis `remove_deck`, préviennent le créateur du signalement | 1, 1 |
| Un signalement envoyé, commenté ou répondu prévient le créateur | **0, 0, 0** (F1) |
| Colonnes : `follow_creator` et `add_report`, deux fautes chacun | 1 partout |
| `open_only` ignoré | 2 |

  La copie a été comparée au commit après les essais : identique. Le dépôt n'a jamais été modifié.

- [x] Les cinq fonctions retirées :

| Test retiré | Ce qu'il tenait | Maintenant |
| --- | --- | --- |
| `…never_sees_the_reports_on_a_deck_they_created` | Liste vide, ni réponse ni état | Inversé par D-162 : AC1 |
| `once_the_deck_is_deleted…` | Pareil, deck effacé | Inversé : test du deck effacé |
| `the_report_follows_the_role_of_creator` | Pareil, rôle reçu | Inversé : même test. Le suivi des colonnes a le sien |
| `…keeps_its_reports_from_all_who_created_it` | Pareil, rôle transmis | Inversé : AC3. Pour un ancien créateur ordinaire, tenu par AC4 |
| `…never_moderates_a_deck_they_created` | Ni retrait ni retour | Inversé : AC2 et AC3. « Pas de retour sans accord » y reste vérifié |

## Regressions
- [x] Decks des autres : `test_reports.py` passe sans changement d'assertion pour les cinq tests gardés.
- [x] Republier demande toujours un accord, administrateur compris (app lancée : refus, accord, puis réussite).
- [x] « Mes signalements » montre toujours « Vous ».

## Documents
- [x] `docs/prd.md` (règle, CA-50, CA-51), `docs/deployment.md`, `docs/stories.md` et `docs/storyboards.html` : chaque phrase changée est vraie. s52 reste « à faire » jusqu'à sa fusion, comme s49 avant elle.
- [x] `docs/architecture.md` : vrai, sauf une phrase ambiguë (F3).

## Écrans regardés

Build de production sur 127.0.0.1:3152, API sur 8152, base jetable. Signaler, Modération et Mes signalements, en français et en anglais, à 320, 375 et 1280 px, avec un pseudonyme de 30 caractères. Axe ne signale rien, aucun défilement horizontal, aucune erreur de page. Le message est le même sur le deck d'un administrateur et sur celui d'une autre personne. Un seul thème regardé ; les six sont dans le relevé.

## Findings

- **F1** — minor — `api/tests/services/test_reports.py:176` — le commentaire dit « nothing says that there is a report », mais les notifications de départ sont lues **après** l'envoi des signalements. Le test ne voit donc que ce que font `set_state` et `remove_deck`. Une notification au créateur à l'envoi, au commentaire ou à la réponse laisse tout vert (trois essais). **Le code est juste** : app lancée, le créateur ne reçoit rien. À corriger : lire `before` avant l'envoi, puis ajouter un commentaire et une réponse. — open
- **F2** — minor, **existait avant cette story** — `api/src/learning_app_api/services/reports.py:158` — le nouveau texte de `remove_deck` (« without who removed it ») n'est pas vrai dans tous les cas. Rien n'y dit qui a signalé, ni qu'il y a eu un signalement : D-73 tient. Le détail est donné à part, car le dépôt est public. La correction demande une décision. — open
- **F3** — minor — `docs/architecture.md:290` — « Il est donc juge de ses decks » vient après deux phrases sur les autres créateurs et sur les colonnes : on ne sait plus qui est « Il ». À corriger : écrire « L'administrateur », ou placer la phrase juste après celle sur D-162. — open

Déjà signalés par le design, hors de cette story : un texte vide donne une erreur générale (revu ici, code `text_empty`), « Prendre en charge » refusé n'affiche rien, et les signalements traités ne sont pas dans la modération.

## Not verified

| Quoi | Pourquoi | Geste à faire |
| --- | --- | --- |
| `moderation.spec.ts` sur la stack Docker, à cette revue | Repris du relevé ; repasse au ship | `make test-e2e` avec le filtre du plan |
| Turso | Repris du relevé, non relancé | — |
| Retour réel à la version précédente | Aucune version en ligne. Seule l'écriture des colonnes est prouvée | À essayer avec « Instant Rollback » après une mise en ligne |
| Retrait du rôle d'administrateur dans l'app | Il arrive avec s51 | Vérifier alors qu'un ancien administrateur ne voit plus rien |
| Obligations du DSA pour un administrateur juge de son contenu | Question juridique | Avis avant l'ouverture au public |
| Lecteur d'écran, Safari, Firefox, vrai téléphone | Seul Chromium a servi | VoiceOver dans Safari : ouvrir « Signaler », entendre le message avant les champs |
| `make security` | Il tourne en CI | Lire son résultat sur la PR |

Commandes à `—` dans `AGENTS.local.md`, donc non lancées : `Deploy`, `Smoke test`, `Rollback`, `Secret scan`.

Issues #27, #33, #37 et #54 : à fermer par la personne après la fusion, en citant D-162.

Nettoyage : les deux serveurs sont arrêtés, le dossier de travail est supprimé, `git diff --exit-code` et `git status` sont propres.

## Verdict
Max severity: minor
Ship allowed: yes
