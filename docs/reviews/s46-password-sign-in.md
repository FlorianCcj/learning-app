# Review — Story s46-password-sign-in

> Fresh-context review. Each issue classified: critical / major / minor.
> Diff reviewed: `git diff ef1a9ec...94db6c55ab414faf139809cd28ec9157078402f7`, story diff, avec une attention particulière à la correction `git diff bc71ad0 94db6c5`

Review status: complete
Reviewed head: 94db6c55ab414faf139809cd28ec9157078402f7
Review scope: story

> Le dépôt est public : ce rapport dit quelle règle manque, jamais comment en profiter, et ne donne aucune mesure. Les détails sont remis à part.

## Fix history

| Attempt | Trigger | Before | After | Status | Duration / evidence |
| --- | --- | --- | --- | --- | --- |
| 1 | critical (F1) | bc71ad0b25365d7389a26a34bf778ccce66fb31e | 94db6c55ab414faf139809cd28ec9157078402f7 | reviewed | 2026-12-22T20:42Z, revue finie le 2026-12-23 ; F1, F2, F4 et F5 fermés, F3 en partie ; F6 à F9 nouveaux |
| 2 | major (F7, demandé par la personne) | 94db6c55ab414faf139809cd28ec9157078402f7 | — | started | 2026-12-23T10:10Z ; F3, F6, F7, F8, F9 |

Critical fixes used: 1 / 2
Major fixes used: 1 / 1
Fix action: review

Demandé par la personne le 2026-12-22 : corriger les cinq constats, avec pour F3 la correction proposée (le blocage reste, le message conseille l'autre identifiant, la documentation dit le vrai risque), et appliquer la règle de taille de F1 aux noms d'étiquettes (`routes/labels.py`), hors de cette story.

Demandé par la personne le 2026-12-23 : corriger les cinq constats restants avant la PR. `Fix level` reste `critical` : sans cette demande, aucune correction n'était due.

## Plan compliance
- [x] Les dix tâches sont présentes. Les ajouts d'après la revue sont écrits dans le plan (tailles, `Retry-After`, quatre tests). La borne étendue aux autres noms dépasse la demande, mais suit la même règle ; elle a un effet de bord (F6).
- [x] Interdits vérifiés un par un : diff vide pour `auth/google.py`, `web/app/sign-in/welcome/`, `web/app/sign-in/mock/` et les fichiers de paquets ; `/mock` et `/account` changent seulement par la taille des textes, ce que le plan permet ; signature de `create_account` intacte ; rien de s47 à s53 ; `ADMIN_GOOGLE_IDS` intact ; aucun `.env` ; tests gelés intacts.

## Anti-hallucination
- [x] Références ouvertes et exécutées : `Field(max_length=…)` sur `SecretStr`, `Name`, `Names`, `PASSWORD_MAX_TYPED`, `retry_after`, `PasswordRefused`. Le contrat produit par le code est identique à `web/lib/api/openapi.json`.
- [ ] Logique plausible mais fausse : F7, le commentaire de `TRY_AGAIN` ne vaut pas pour `invalid_request`.
- [ ] Le code fait ce qu'il dit : oui, mais deux phrases de `docs/architecture.md` promettent trop (F3, F8).

## Rules compliance
- [x] Conventions : `.claude/rules/api-routes.md` (type, taille, format par le modèle) est tenue sur les routes de la story.
- [x] `docs/review-rules.md` : absent.
- [x] ADR 159, 160 (l'avertissement) et 163 respectés. ADR 164 est `proposed`, à accepter par la personne ; le code y est conforme.
- [x] Outils du profil seulement (Playwright).
- [x] Design : aucun composant ni token ajouté ; les messages passent par `useErrorText` et montrent leur code.

## Tests
- [x] `docs/verif/` ne contient que des `.md`.
- [x] Relevé à jour : `Tree:` égale `git rev-parse 'HEAD^{tree}'` (`fafd3bbb…`), statut `complete`, codes de sortie à 0. Repris sans relancer : `make check` (945 tests API, 67 site, types, build), `make test-turso` (945), `make test-stack` (32). `ztp-gate` n'est pas installé : contrôles faits à la main.
- [x] Gel tenu : `git diff --exit-code 8288b92 HEAD` sur les quatre fichiers gelés, code 0.
- [x] Un test par critère, AC1 à AC11 ; AC12 par `UI check`. 25 tests pour un budget de 25.
- [x] Neutralisation, sur les cinq fichiers concernés (26 tests verts au départ) :

| Règle retirée | Rouges |
| --- | --- |
| Taille brute du mot de passe, dans `domain/accounts.py` | 1 |
| Taille du mot de passe, dans le modèle | 1 |
| Taille de l'identifiant et de l'adresse, dans le modèle | 2 |
| Taille d'un nom (`routes/texts.py`) | 2 |
| `Retry-After` | 1 |
| Règle centrale : même calcul pour un compte inconnu | 1 (AC7) |
| Règle centrale : blocage de l'identifiant | 3 (dont AC8) |
| Plafond d'un réglage de longueur (`config.py`) | **0**, voir F9 |

  Fichiers restaurés : `git diff --exit-code` à 0, `git status` propre, même arbre.
- [x] Aucun test devenu inutile.

## Regressions
- [ ] Une : F6. Le reste a été essayé :

| Sujet | Constat |
| --- | --- |
| Noms déjà en base plus longs que 200 | Toujours lus : decks, étiquettes, groupes, catalogue, révision et export répondent 200. Les renvoyer tels quels est refusé, comme avant, avec un autre code |
| Imports CSV et Markdown | Réglages au maximum, noms de 200, 201 et 500 caractères : aperçu et confirmation aboutissent, et le rapport dit ce qui est laissé de côté |
| Import Anki | Lecture du code seulement : les noms y sont déjà coupés ou écartés avant la réponse |
| Formulaires du site | Tous affichent `invalid_request`. Au-delà de 200 caractères, le message ne nomme plus le champ ni sa limite ; entre la limite et 200, la réponse d'avant reste. Prévu par le plan |
| Réglage au-dessus de 200 | L'app refuse de démarrer et nomme le réglage. À dire dans la PR |
| Notes gardées sans réseau | Comportement identique à `dev`, mais défectueux : F7 |

## Contrôle de sécurité

| Sujet | Constat | Preuve |
| --- | --- | --- |
| Savoir si un compte existe | Même statut, même corps, mêmes en-têtes, `Retry-After` compris, pour un compte connu, inconnu ou du faux Google. L'inscription dit qu'une adresse est prise (D-159) | API lancée |
| Temps de réponse | Le même pour ces trois cas | Mesure du service |
| Limite des essais | Comptée avant la vérification, sur la clé qui sert à la recherche | Lecture, neutralisation |
| Adresse non vérifiée | Partages, invitations, notifications et recherche par adresse exigent un `google_id` | Lecture, AC10 |
| Sessions | Toujours un nouveau jeton ; seule une session sans compte est reprise | Lecture |
| Page à retrouver | Aucune sortie du site ; taille bornée | Tests, API lancée |
| Mot de passe | L'erreur interne de Pydantic contient la valeur, mais elle n'est ni renvoyée ni écrite : réponse `invalid_request`, zéro occurrence dans les journaux de l'API en mode `debug` et du site | API et site lancés |
| Ordre des contrôles | Origine, puis limites générales, puis lecture et modèle, puis limite de connexion par adresse IP. Une demande sans la bonne origine est refusée même si son corps est illisible | API lancée |
| Production | `password` seul mode accepté, et mode par défaut | Lecture, AC1 et AC2 |
| Migration 0027 | Aller, retour et aller : la colonne apparaît, disparaît, revient. L'ancienne version croirait vérifiées les adresses tapées : la PR doit le dire | Base jetable |

## Findings

- **F1 — critical — `routes/auth.py`, `domain/accounts.py` — closed.**
  Les textes envoyés aux deux routes n'avaient pas de taille maximale.
  *Preuve de fermeture* : chaque texte trop long est refusé aussitôt par le modèle, sur les deux routes, de la même façon pour un compte connu ou non. Le mot de passe est aussi borné dans le domaine. Au maximum accepté, la réponse reste normale. Quatre neutralisations, toutes rouges.

- **F2 — minor — `services/limits.py`, `store/accounts.py` — closed.**
  Un demi-caractère Unicode donnait une erreur 500.
  *Preuve de fermeture* : `invalid_request` sur les deux routes, couvert par `test_every_text_sent_at_the_door_has_a_greatest_size`.

- **F3 — minor — `docs/architecture.md:286`, `docs/plans/s46-password-sign-in.md:78` — open, corrigé en partie.**
  Fait : le message conseille l'autre identifiant, dans les mêmes termes pour un compte inconnu, en français et en anglais ; la documentation dit que le blocage peut être renouvelé.
  Reste : « La personne entre toujours avec son autre identifiant » promet trop. Chaque identifiant se bloque séparément, donc rien ne garantit que l'autre soit libre.
  *Preuve* : les deux bloqués, le bon mot de passe est refusé avec chacun, sur l'API lancée.
  *Correction* : écrire « entre avec son autre identifiant, s'il n'est pas bloqué lui aussi » aux deux endroits et dans la PR.

- **F4 — minor — `AGENTS.md`, `AGENTS.local.md:257` — closed.**
  *Preuve de fermeture* : la règle « Auth » et la ligne sur la production disent D-159 ; la partie projet d'`AGENTS.md` est identique à `AGENTS.local.md` ; « Google uniquement » n'existe plus hors des archives et de ce rapport.

- **F5 — minor — `routes/errors.py` — closed.**
  *Preuve de fermeture* : `Retry-After` présent sur les deux sortes de 429, avec la même valeur pour un compte connu ou inconnu. Neutralisation : 1 rouge.

- **F6 — minor — `routes/catalog.py:89`, `web/app/catalog/page.tsx:36` — open, nouveau, vient de la correction.**
  Dans le catalogue, chercher une étiquette publique de plus de 200 caractères affiche « Un problème est survenu » au lieu d'une liste vide.
  *Preuve* : la même recherche répond 200 et une liste vide à bc71ad0, 422 à 94db6c5 ; dans Chromium, page d'erreur (500), par l'adresse comme par le formulaire. Le champ « Nom du deck » a déjà ce défaut sur `dev`, au-delà de 100 caractères.
  *Correction* : montrer le refus dans la page, ou poser `maxLength` sur les deux champs et couper les valeurs de l'adresse avant l'appel.

- **F7 — major — `web/lib/review/outbox.ts:31`, `web/lib/review/ratings.ts:18` — open, nouveau, comportement déjà présent sur `dev`.**
  Une note que l'API juge mal formée est renvoyée sans fin et bloque toutes celles qui la suivent sur cet appareil. `invalid_request` est rangé parmi les « refus qui ne disent rien de la note elle-même », alors qu'il parle de la note et ne changera pas. Avant, le code inconnu devenait `unexpected`, réessayé aussi : la correction ne crée pas le défaut, elle l'écrit.
  *Quand* : une note datée de plus de 366 jours, par exemple donnée avec une horloge d'appareil très en retard, corrigée ensuite.
  *Preuve* : le vrai `outbox.ts` contre l'API lancée. Une telle note, puis trois notes du jour : quatre envois, tous pour la première, et quatre notes toujours en attente. Même résultat avec les fichiers de `dev`.
  *Correction* : dans `ratings.ts`, plafonner `age_seconds` à 366 jours. L'API répond alors `rating_too_old`, la note est comptée comme refusée et les suivantes partent. Ou retirer `invalid_request` de `TRY_AGAIN`. À couvrir dans `outbox.test.ts`.

- **F8 — minor — `docs/architecture.md:308` — open, nouveau.**
  « Un texte reçu a une taille maximale, vérifiée par le modèle de la route avant toute lecture » est plus large que le code.
  *Correction* : limiter la phrase aux noms et à la connexion.

- **F9 — minor — `api/src/learning_app_api/config.py:84,106,112,114` — open, nouveau.**
  Aucun test ne tient le plafond de 200 des quatre réglages. Sans lui, une instance accepterait un réglage que les routes ne respectent pas.
  *Preuve* : plafond de `LABEL_NAME_MAX_CHARS` retiré, 130 tests verts, 0 rouge.
  *Correction* : le budget est atteint ; ajouter une vérification à un test existant de `test_config.py`, ou lire le plafond et `NAME_MAX_CHARS` dans une seule constante.

## Not verified
- **Tests du navigateur** (`make test-e2e`, `password.spec.ts` compris) : prévus au ship. Le relecteur a parcouru dans Chromium l'inscription, ses refus, le blocage dans les deux langues, l'entrée par l'autre identifiant, le catalogue et la création d'un deck.
- **Les six thèmes** : repris du premier relevé ; deux captures de la correction regardées (français à 320 px, anglais à 375 px).
- **Vercel** : Argon2id, taille maximale d'une demande, en-tête d'adresse IP. Au premier déploiement, s'inscrire puis se connecter ailleurs.
- **Turso** : les essais de cette revue ont été faits sur SQLite ; le relevé couvre la suite sur Turso.
- **Vrai Google** : jamais appelé. **Fichier Anki** : aucun essayé avec des noms très longs.
- **Non lancés** : `make security` (CI). `Secret scan`, `Deploy`, `Smoke test` et `Rollback` valent `—`.
- **À faire par une personne** : essayer un gestionnaire de mots de passe, Safari sur un iPhone, Firefox et un lecteur d'écran sur `/sign-in` et `/sign-in/new` ; accepter ou non l'ADR 164 ; confirmer le risque de F3 tel qu'il sera réécrit.

## Verdict
Max severity: major
Ship allowed: yes
