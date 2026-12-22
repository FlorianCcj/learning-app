# Review — Story s46-password-sign-in

> Fresh-context review. Each issue classified: critical / major / minor.
> Diff reviewed: `git diff ef1a9ec...bc71ad0` (`origin/dev...feature/s46-password-sign-in`), story diff

Review status: complete
Reviewed head: bc71ad0b25365d7389a26a34bf778ccce66fb31e
Review scope: story

> Le dépôt est public : l'appelant a retiré de F1 et de F3 la manière de les exploiter et les mesures. Le relecteur les a remises à part. Aucune gravité n'a changé.

## Fix history

| Attempt | Trigger | Before | After | Status | Duration / evidence |
| --- | --- | --- | --- | --- | --- |
| 1 | critical (F1) | bc71ad0b25365d7389a26a34bf778ccce66fb31e | — | started | 2026-12-22T20:42Z ; F1 à F5 |

Critical fixes used: 1 / 2
Major fixes used: 0 / 1
Fix action: review

Demandé par la personne le 2026-12-22 : corriger les cinq constats, avec pour F3 la correction proposée (le blocage reste, le message conseille l'autre identifiant, la documentation dit le vrai risque), et appliquer la règle de taille de F1 aux noms d'étiquettes (`routes/labels.py`), hors de cette story.

## Plan compliance
- [x] Les dix tâches sont présentes. Seul ajout hors plan : `SIGN_IN_RATE_LIMIT_ADDRESS` dans `Makefile`, nécessaire aux tests du navigateur.
- [ ] **Une promesse du plan n'est pas tenue** : « 128 borne le calcul » (voir F1).
- [x] Interdits vérifiés un par un : diff vide pour `auth/google.py`, `welcome/` et `mock/` ; `/callback`, `/mock`, `/pending` et `/account` inchangés ; signature de `create_account` inchangée ; aucun paquet ajouté ; rien de s47 à s53 ; `ADMIN_GOOGLE_IDS` intact ; aucun `.env` ; tests gelés intacts.

## Anti-hallucination
- [x] Références ouvertes : `Argon2id.derive_phc_encoded` et `verify_phc_encoded`, `SecretStr`, `ButtonLink`, `useSend`, `fieldOf`, `safe_destination`, `getInstance`. Elles existent et s'exécutent.
- [ ] Logique plausible mais fausse : F1.
- [ ] Le code fait ce qu'il dit : sauf le commentaire « bounds the computation » (`domain/accounts.py:62`), voir F1.

## Rules compliance
- [ ] Conventions : `.claude/rules/api-routes.md` demande que le modèle valide type, **taille** et format. Les deux nouveaux modèles ne valident pas la taille (F1).
- [x] `docs/review-rules.md` : absent.
- [x] ADR 159, 160 (l'avertissement) et 163 respectés. ADR 164 est `proposed`, à accepter par la personne ; le code y est conforme.
- [x] Outils du profil seulement (Playwright).
- [x] Design : composants et tokens existants, intention des écrans respectée.

## Tests
- [x] `docs/verif/` ne contient que des `.md`.
- [x] Relevé de vérification à jour : `Tree:` égale `git rev-parse 'HEAD^{tree}'` (`c229823f…`), statut `complete`, codes de sortie à 0. Repris sans relancer : `make check` (941 tests API, 67 site), types, `make test-turso`, `make test-stack` (32), build. `ztp-gate` n'est pas installé : contrôles faits à la main.
- [x] Gel tenu : `git diff --exit-code 8288b92 HEAD` sur les quatre fichiers gelés, code 0.
- [x] Un test par critère, AC1 à AC11 ; AC12 par `UI check`. 21 tests pour un budget de 25.
- [x] Contrôle par neutralisation, sur les quatre fichiers de tests concernés (20 tests verts au départ) :
  - essai compté **après** la vérification du mot de passe → **1 rouge** (`test_an_attempt_counts_before_the_password_is_checked`) ;
  - `google_id` non exigé dans `invitations_to` → **1 rouge** (`test_ac10_…`) ;
  - fichiers restaurés, `git diff --exit-code` et `git status` propres.
- [x] Aucun test devenu inutile : les anciens réglages et parcours Google sont adaptés, pas doublés.

## Regressions
- [x] Aucune trouvée. Neuf liens « Se connecter », connexion par le faux Google, reprise des decks, profil et export relus. Le faux Google demande un clic de plus, en développement.

## Contrôle de sécurité

| Sujet | Constat | Preuve |
| --- | --- | --- |
| Savoir si un compte existe | Rien à la connexion : statut, corps et en-têtes identiques, blocage compris. L'inscription dit qu'une adresse est prise, comme D-159 l'accepte | API lancée en mode production |
| Temps de réponse | Médianes sur 400 essais : 13,60 ms (compte connu), 13,58 (faux Google), 13,64 (inconnu) | Mesure du service |
| Contourner la limite | La clé comptée est celle de la recherche : aucune autre écriture ne donne de nouveaux essais. Essais simultanés comptés. Un succès n'oublie que son identifiant | Lecture, neutralisation |
| Adresse non vérifiée | Tous les usages de `email`, `Invitation` et `google_id` relus : partages, dossiers, groupes, notifications, export, suppression. Aucun autre accès | `grep` complet, neutralisation |
| Sessions | Toujours un nouveau jeton. Seule une session sans compte est reprise, jamais un autre compte | Cookie planté à l'avance |
| Page à retrouver | Aucune sortie du site | API, et six cas dans Chromium |
| Mot de passe | Absent des journaux, des erreurs et des adresses de page, même avec un formulaire envoyé sans JavaScript | Navigateur et journaux |
| Autre site | Refus 403 `wrong_origin` sans `Origin` ou avec un autre | Requêtes réelles |
| Production | Mode `password` seul accepté, par défaut aussi | Lecture, tests AC1 et AC2 |
| Migration 0027 | Une colonne vide ajoutée ; `downgrade` la retire. L'ancienne version croirait vérifiées les adresses tapées : la PR doit le dire | Lecture ; aller et retour repris du relevé |

`PASSWORD_MIN_CHARS` de 8 à 128 : accepté, D-159 le veut réglable et le défaut reste 16. Bouton Google : en développement seulement, conforme au plan.

## Findings

- **F1 — critical — `api/src/learning_app_api/routes/auth.py:51-64`, `domain/accounts.py:77-84` — open.**
  Les textes envoyés aux deux nouvelles routes n'ont pas de taille maximale dans le modèle : l'app peut cesser de répondre.
  *Preuve* : reproduit par le relecteur, puis par l'appelant, sur une base jetable.
  *Correction* : borner chaque texte dans le modèle, comme `NewAccess.to` (`routes/sharing.py`), et la taille brute du mot de passe avant toute autre opération. Laisser passer 128 caractères aux accents tapés à part. Le refus ne dépend pas du compte. Ajouter un test par route (quatre places restent), puis `make contract`.

- **F2 — minor — `api/src/learning_app_api/services/limits.py:84`, `store/accounts.py:45` — open.**
  Un demi-caractère Unicode dans l'identifiant ou l'adresse donne une erreur 500.
  *Preuve* : trois demandes réelles. Rien n'est écrit ni révélé, aucun essai n'est gagné, et un navigateur ne l'envoie pas.
  *Correction* : la limite de taille de F1 le refuse aussi, essayé avec le `pydantic` du projet. À couvrir dans le même test.

- **F3 — minor — `docs/architecture.md:286`, `docs/plans/s46-password-sign-in.md` (« Risque accepté ») — open.**
  Le risque accepté est décrit trop petit : le blocage d'un identifiant peut être renouvelé. Avec son autre identifiant, la personne entre.
  *Preuve* : une journée simulée.
  *Correction* : le dire dans `architecture.md` et dans la PR, et le faire confirmer par la personne. Le message `sign_in_blocked` pourrait aussi conseiller l'autre identifiant, dans les mêmes termes pour tous.

- **F4 — minor — `AGENTS.md:523` et `:535`, `AGENTS.local.md:257` — open.**
  `AGENTS.md` dit encore « Google uniquement, en prod » : les agents de s47 à s53 liront une règle fausse. `docs/stories.md` demande de le mettre à jour dans la même PR. La ligne 257 oublie que Google est aussi refusé en production.
  *Correction* : compléter la ligne 257, puis la personne relance `install.sh` avant la fusion.

- **F5 — minor — `api/src/learning_app_api/routes/errors.py:52` — open.**
  Les refus 429 des deux nouvelles routes n'ont pas d'en-tête `Retry-After`, alors que la limite existante l'envoie (`auth/limits.py:38`).
  *Correction* : l'ajouter quand la durée est connue, avec la même valeur pour un compte inconnu.

## Not verified
- **Tests du navigateur** (`make test-e2e`, `password.spec.ts` compris) : prévus au ship. Le relecteur a parcouru l'inscription, les refus, la connexion et les retours dans Chromium, en français, à 375 px.
- **Les six thèmes et l'anglais** : repris du relevé ; deux captures regardées, la seconde en anglais, sombre, à 320 px.
- **Vercel** : Argon2id, taille maximale d'une demande, en-tête d'adresse IP. Au premier déploiement, s'inscrire puis se connecter ailleurs.
- **Turso** : F1 et les mesures de temps ont été faites sur SQLite.
- **Vrai Google** : jamais appelé.
- **Non lancés** : `make security` (CI). `Secret scan`, `Deploy`, `Smoke test` et `Rollback` valent `—`.
- **À faire par une personne** : essayer un gestionnaire de mots de passe, Safari sur un iPhone, Firefox et un lecteur d'écran sur `/sign-in` et `/sign-in/new`. Accepter ou non l'ADR 164.

## Verdict
Max severity: critical
Ship allowed: no
