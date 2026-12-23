# Review — Story s46-password-sign-in

> Fresh-context review. Each issue classified: critical / major / minor.
> Diff reviewed: `git diff 94db6c55ab414faf139809cd28ec9157078402f7 b0e78e061a35f527f8a6fa59f2430dc869969c74`, diff de correction, avec les appelants touchés. Le reste de la story est repris de la revue de 94db6c5 et marqué comme tel.

Review status: complete
Reviewed head: b0e78e061a35f527f8a6fa59f2430dc869969c74
Review scope: correction

> Le dépôt est public : ce rapport dit quelle règle manque, jamais comment en profiter, et ne donne aucune mesure. Les détails sont remis à part.

## Fix history

| Attempt | Trigger | Before | After | Status | Duration / evidence |
| --- | --- | --- | --- | --- | --- |
| 1 | critical (F1) | bc71ad0b25365d7389a26a34bf778ccce66fb31e | 94db6c55ab414faf139809cd28ec9157078402f7 | reviewed | 2026-12-22T20:42Z, revue finie le 2026-12-23 ; F1, F2, F4 et F5 fermés, F3 en partie ; F6 à F9 nouveaux |
| 2 | major (F7, demandé par la personne) | 94db6c55ab414faf139809cd28ec9157078402f7 | b0e78e061a35f527f8a6fa59f2430dc869969c74 | reviewed | 2026-12-23T10:10Z ; F3, F6, F7 et F9 fermés, F8 en partie ; F10 à F14 nouveaux, tous mineurs |

Critical fixes used: 1 / 2
Major fixes used: 1 / 1
Fix action: none

Demandé par la personne le 2026-12-22 : corriger les cinq constats, avec pour F3 la correction proposée (le blocage reste, le message conseille l'autre identifiant, la documentation dit le vrai risque), et appliquer la règle de taille de F1 aux noms d'étiquettes (`routes/labels.py`), hors de cette story.

Demandé par la personne le 2026-12-23 : corriger les cinq constats restants avant la PR. `Fix level` reste `critical` : sans cette demande, aucune correction n'était due.

## Plan compliance
- [x] La correction ne touche que F3, F6, F7, F8 et F9. Chaque ajout est écrit dans le plan (page du catalogue, note mal formée, constante unique, fichiers, tests). Rien de plus.
- [x] Interdits : aucun fichier de `auth/google.py`, `web/app/sign-in/`, `e2e/`, des paquets ou des migrations dans ce diff ; rien de s47 à s53 ; aucun `.env`. *Repris de la revue de 94db6c5* : les dix tâches sont présentes, les interdits de la story sont tenus.

## Anti-hallucination
- [x] Références ouvertes et exécutées : `NAME_MAX_CHARS` (`config.py`, repris par `routes/texts.py`), `ageInSeconds`, `toRefusal`, `Message`, `useErrorText`, `maximum` de `NewRating.age_seconds` dans le contrat, `YEAR` de `routes/review.py`. `TEXT_MAX_CHARS` vaut bien la limite de `text` dans `routes/catalog.py`.
- [ ] Logique plausible mais fausse : F11, l'âge plafonné peut être accepté à la place du vrai.
- [ ] Le code fait ce qu'il dit : une phrase reste un peu trop large (F8), un message donne une raison fausse (F10).

## Rules compliance
- [x] Conventions : règles des zones `api-routes` et `web` tenues ; l'erreur du catalogue passe par `useErrorText` et montre son code ; aucun texte en dur.
- [x] `docs/review-rules.md` : absent.
- [x] ADR 101, 150 et 160 respectés par la correction. *Repris de la revue de 94db6c5* : ADR 159 et 163 respectés ; ADR 164 est `proposed`, à accepter par la personne.
- [x] Outils du profil seulement (Playwright).
- [x] Design : composant `Message` existant, aucun token ajouté.

## Tests
- [x] `docs/verif/` ne contient que des `.md`.
- [x] Relevé à jour : `Tree:` égale `git rev-parse 'HEAD^{tree}'` (`1b46d7bc…`), statut `complete`. Repris sans relancer : `make check` (949 tests API, 67 site, types, build), `make test-stack` (32, lancé par le contexte principal ; un premier essai avait échoué, Docker étant arrêté). `make test-turso` n'a pas été relancé : rien de la base n'a changé ; il était vert (945) sur l'arbre de 94db6c5. `ztp-gate` n'est pas installé : contrôles faits à la main.
- [x] Gel tenu : `git diff --exit-code 8288b92 HEAD` sur les quatre fichiers gelés, code 0.
- [x] 25 tests pour un budget de 25 : les vérifications ajoutées sont dans deux tests existants. *Repris de la revue de 94db6c5* : un test par critère, AC1 à AC11 ; AC12 par `UI check`.
- [x] Neutralisation des vérifications ajoutées (départ : 6 tests verts dans `outbox.test.ts`, 108 dans `test_config.py`) :

| Règle retirée | Rouges |
| --- | --- |
| `invalid_request` de nouveau réessayé | 1 |
| Plafond de l'âge d'une note | 1 |
| Compte des notes laissées de côté | 1 |
| Plafond de `PSEUDONYM_MAX_CHARS` | 1 |
| Plafond de `DECK_NAME_MAX_CHARS` | 1 |
| Plafond de `LABEL_NAME_MAX_CHARS` | 1 |
| Plafond de `PUBLIC_TAG_MAX_CHARS` | 1 |
| Valeur de `NAME_MAX_CHARS` changée | 1, dans `test_labels.py` |

  Fichiers restaurés : `git diff --exit-code` à 0, `git status` propre, même arbre.
- [x] *Repris de la revue de 94db6c5* : neutralisations de la taille des textes, de `Retry-After`, du même calcul pour un compte inconnu (AC7) et du blocage (AC8), toutes rouges.
- [x] Aucun test devenu inutile.

## Regressions
- [x] Aucune par rapport à `dev`. Essayé sur l'API et le site lancés (build du relevé, base jetable) :

| Sujet | Constat |
| --- | --- |
| Appelants de `getCatalog` | Un seul, la page du catalogue |
| 401, 403, 404, 429, 500 et 503 du catalogue | Toujours la page d'erreur |
| 422 sans code connu | Refus dans la page, avec `http_422` |
| Focus après un refus, puis après la correction | Reste sur « Chercher » ; le refus est annoncé (`role="alert"`) |
| Notes, trouble passager : 401, 403 `wrong_origin`, 404 et 405 sans code de l'app, 413, 429, 500, 502, 503, 504, 422 et 200 illisibles, coupure | Rien n'est perdu, un seul envoi à la fois, les notes restent sur l'appareil |
| Notes gardées par un site et une API de versions différentes | Le contrat d'une note n'a pas changé sur cette branche. Site et API sont mis en ligne ensemble. À retenir : un futur contrat incompatible écarterait des notes, en les comptant, au lieu de les garder |

- *Repris de la revue de 94db6c5* : noms déjà en base de plus de 200 caractères toujours lus ; imports CSV et Markdown aux limites corrects ; formulaires du site affichant `invalid_request` ; réglage au-dessus de 200 refusé au démarrage, à dire dans la PR.

## Contrôle de sécurité

*Repris de la revue de 94db6c5 : la correction ne touche à aucun de ces points.*

| Sujet | Constat | Preuve |
| --- | --- | --- |
| Savoir si un compte existe | Même statut, même corps, mêmes en-têtes, `Retry-After` compris, pour un compte connu, inconnu ou du faux Google. L'inscription dit qu'une adresse est prise (D-159) | API lancée |
| Temps de réponse | Le même pour ces trois cas | Mesure du service |
| Limite des essais | Comptée avant la vérification, sur la clé qui sert à la recherche | Lecture, neutralisation |
| Adresse non vérifiée | Partages, invitations, notifications et recherche par adresse exigent un `google_id` | Lecture, AC10 |
| Sessions | Toujours un nouveau jeton ; seule une session sans compte est reprise | Lecture |
| Page à retrouver | Aucune sortie du site ; taille bornée à la connexion et à l'inscription | Tests, API lancée |
| Mot de passe | Ni renvoyé ni écrit : réponse `invalid_request`, zéro occurrence dans les journaux de l'API en mode `debug` et du site | API et site lancés |
| Ordre des contrôles | Origine, puis limites générales, puis lecture et modèle, puis limite de connexion par adresse IP | API lancée |
| Production | `password` seul mode accepté, et mode par défaut | Lecture, AC1 et AC2 |
| Migration 0027 | Aller, retour et aller. L'ancienne version croirait vérifiées les adresses tapées : la PR doit le dire | Base jetable |

## Findings

- **F1 — critical — `routes/auth.py`, `domain/accounts.py` — closed** (revue de 94db6c5).
  Les textes envoyés aux deux routes n'avaient pas de taille maximale. *Preuve* : chaque texte trop long est refusé par le modèle, sur les deux routes ; quatre neutralisations rouges.

- **F2 — minor — `services/limits.py`, `store/accounts.py` — closed** (revue de 94db6c5).
  Un demi-caractère Unicode donnait une erreur 500. *Preuve* : `invalid_request`, couvert par `test_every_text_sent_at_the_door_has_a_greatest_size`.

- **F3 — minor — `docs/architecture.md:286`, `docs/plans/s46-password-sign-in.md:79` — closed.**
  La documentation promettait que l'autre identifiant ouvrait toujours. *Preuve* : les deux textes disent « s'il n'est pas bloqué lui aussi : chacun se bloque séparément », ce que fait le code ; « toujours » n'existe plus. La phrase sur les codes de secours correspond à D-160 et à s48 AC9, et dit qu'ils sont à venir. La PR doit reprendre ces mots.

- **F4 — minor — `AGENTS.md`, `AGENTS.local.md` — closed** (revue de 94db6c5). *Preuve* : la règle « Auth » et la ligne sur la production disent D-159.

- **F5 — minor — `routes/errors.py` — closed** (revue de 94db6c5). *Preuve* : `Retry-After` sur les deux sortes de 429 ; neutralisation : 1 rouge.

- **F6 — minor — `web/app/decks/data.ts:234`, `web/app/catalog/page.tsx`, `catalog-filters.tsx` — closed.**
  Une recherche trop longue montrait la page d'erreur. *Preuve*, dans Chromium, en français et en anglais : étiquette trop longue, onze étiquettes, texte et langue trop longs donnent 200, le refus et son code, et la saisie du texte et des étiquettes reste. Le champ s'arrête à 100 caractères.

- **F7 — major — `web/lib/review/outbox.ts`, `web/lib/review/ratings.ts` — closed.**
  Une note mal formée bloquait toutes les suivantes. *Preuve*, vrai site et vraie API : sept notes ou annulations refusées (trop vieille, identifiant, réponse, date ou carte illisible, annulation mal formée ou inconnue), puis trois notes du jour : les trois arrivent, rien ne reste sur l'appareil. Aucune note essayée ne provoque d'erreur 500, qui serait encore réessayée. Aucun trouble passager ne fait perdre de note (tableau ci-dessus), sauf F14, déjà sur `dev`.

- **F8 — minor — `docs/architecture.md:308` — open, corrigé en grande partie.**
  La phrase sur les cartes est juste, et celle sur les noms et la connexion l'est pour les deux routes du mot de passe. Elle dit encore « un nom reçu » et « chaque texte envoyé pour se connecter » : un pseudonyme reçu hors de `routes/texts.py` et des paramètres d'adresse de la connexion n'ont pas de taille dans leur modèle. Aucune faiblesse connue : c'est la phrase qui dépasse le code.
  *Correction* : écrire « Un nom donné à un objet ou à un compte, et chaque texte envoyé à `/auth/sign-in` et `/auth/sign-up` ».

- **F9 — minor — `api/src/learning_app_api/config.py`, `api/tests/test_config.py` — closed.**
  Aucun test ne tenait le plafond des quatre réglages. *Preuve* : chaque plafond retiré donne exactement 1 rouge ; une seule constante sert aux réglages et aux routes.

- **F10 — minor — `web/messages/fr.json:200`, `web/messages/en.json:200` — open, nouveau.**
  Le bandeau dit « les cartes ont changé ou ne sont plus là » pour toute note laissée de côté, même trop vieille ou mal formée. Déjà faux sur `dev` pour une note trop vieille ; la correction de F7 l'étend aux notes mal formées et à celles de plus de 366 jours, qui restaient bloquées avant.
  *Preuve* : vu dans Chromium. *Correction* : une phrase sans raison précise, ou qui cite aussi l'âge.

- **F11 — minor — `api/src/learning_app_api/config.py:135`, `web/lib/review/outbox.ts:38` — open, nouveau, vient de la correction.**
  `OFFLINE_RATING_MAX_DAYS` n'a pas de maximum, alors que la route s'arrête à 366 jours. Au-dessus de 365, une note plus vieille est acceptée avec une fausse date, 366 jours, même au-delà de la limite réglée.
  *Preuve* : réglage à 400, notes de 390 et de 500 jours acceptées toutes deux. Sans effet avec la valeur par défaut (30), et mieux qu'avant, où la file se bloquait. Le commentaire et le plan le disent ; `.env.example` et `docs/architecture.md`, non.
  *Correction* : `le=365` sur le réglage, avec un cas de plus dans le test de F9.

- **F12 — minor — `web/app/catalog/page.tsx:55` — open, nouveau, vient de la correction.**
  Après un refus, le nombre de decks trouvés revient dans une zone `aria-live` recréée avec son texte : un lecteur d'écran risque de ne pas l'annoncer.
  *Preuve* : la zone reste la même entre deux recherches réussies, pas après un refus. L'annonce elle-même n'a pas été essayée. Pas pire que `dev`, qui montrait la page d'erreur.
  *Correction* : garder le `<p aria-live>` et ne rendre que son texte sous condition.

- **F13 — minor — `web/app/catalog/catalog-filters.tsx:50` — open, nouveau, déjà sur `dev`.**
  Une langue absente de la liste, donnée par l'adresse, filtre les résultats alors que le champ affiche « Toutes les langues ».
  *Preuve* : un deck public présent, `?language=xx` affiche « Aucun deck trouvé » et « Toutes les langues ». Seule une adresse écrite à la main y mène.
  *Correction* : ignorer une langue hors de `LANGUAGES`.

- **F14 — minor — `web/lib/review/outbox.ts:32` — open, nouveau, déjà sur `dev`.**
  Une note en attente est perdue, mais comptée, si la session n'est plus reconnue : l'API répond `card_not_found`, pris pour un refus de la note. Par lecture, il en va de même pendant la suppression d'un compte, que l'on peut annuler (`account_being_deleted`).
  *Preuve* : session retirée, deux notes en attente, zéro restante. Rare aujourd'hui : une session dure 30 jours sans visite, comme une note. **s47 le rendra plus courant**, en déconnectant les autres appareils.
  *Correction* : une issue, ou le plan de s47 : garder les notes tant que la personne n'est pas reconnue.

Signalé par l'implémenteur, sans constat : les suggestions d'étiquettes reçoivent un 422 muet au-delà de 100 caractères. Déjà sur `dev`, et sans effet : la liste reste vide, et la recherche dit elle-même le refus.

## Not verified
- **Tests du navigateur** (`make test-e2e`, `password.spec.ts` compris) : prévus au ship.
- **Lecteur d'écran** : jamais essayé, donc F12 est une déduction. Geste : dans le catalogue, chercher plus de dix étiquettes, puis corriger, et écouter si le nombre est annoncé.
- **Six thèmes** : deux captures de la correction regardées (français, 375 px, Fiche clair ; anglais, 1280 px, Jeu sombre) ; axe repris du relevé.
- **Vraie coupure du réseau sur un téléphone** : simulée seulement. Geste : noter trois cartes en mode avion, revenir en ligne, vérifier le bandeau.
- **Vercel** : Argon2id, taille maximale d'une demande, en-tête d'adresse IP, passage d'une version à l'autre. Au premier déploiement, s'inscrire puis se connecter ailleurs.
- **Turso** : non relancé sur cet arbre. **Vrai Google** : jamais appelé. **Fichier Anki** : aucun essayé avec des noms très longs.
- **Non lancés** : `make security` (CI). `Secret scan`, `Deploy`, `Smoke test` et `Rollback` valent `—`.
- **À faire par une personne** : essayer un gestionnaire de mots de passe, Safari sur un iPhone et Firefox sur `/sign-in` et `/sign-in/new` ; accepter ou non l'ADR 164 ; confirmer le risque de F3 tel qu'il est maintenant écrit.

## Verdict
Max severity: minor
Ship allowed: yes
