# Review — Story s49-first-admin

> Fresh-context review. Each issue classified: critical / major / minor.
> Diff reviewed: `git diff origin/dev...HEAD` = `0e4f1e7ecb0fe4bac2ec72f7a23b39c9148361a9...972d3632e71fa763e1fa3702444c133bd635d8c0`, la story entière.

Review status: complete
Reviewed head: 972d3632e71fa763e1fa3702444c133bd635d8c0
Review scope: story

## Fix history

| Attempt | Trigger | Before | After | Status | Duration / evidence |
| --- | --- | --- | --- | --- | --- |

Critical fixes used: 0 / 2
Major fixes used: 0 / 1
Fix action: none

## Plan compliance
- [x] Les dix tâches sont dans le diff, rien en plus. L'ordre du « point central » est respecté : lecture, essai compté dans sa propre transaction, puis une seule transaction d'écriture qui relit le compte, la suppression en cours et le rôle, vérifie le code, le marque comme utilisé et donne le rôle.
- [x] Interdits, vérifiés un par un :

| Interdit | Constat |
| --- | --- |
| Tests gelés de s46, s47 et s48, et leurs documents | Diff vide |
| `make_settings` sans code par défaut | Respecté |
| `_not_on_my_deck`, `_not_mine`, `seen_by`, texte du signalement (s52) | Inchangés |
| Ni liste, ni nomination, ni retrait dans l'app (s51) | Respecté |
| `make_tombstone`, `users`, tables existantes | Inchangés. `0029` ajoute deux tables, `downgrade()` les retire |
| Aucun paquet de plus | Respecté |
| Contrat généré, pas écrit à la main | Repris du relevé : `make check` le compare |
| Code jamais dans une adresse, un journal, une erreur, la base en clair ou le navigateur | Respecté, vérifié app lancée |
| Aucun lien vers `/me/administrator`, aucune notification | Respecté |
| Aucun `.env` | Seul `.env.example` est dans le diff |

## Anti-hallucination
- [x] Références ouvertes : `require_account`, `deletion_store.find`, `_count_attempt`, `_attempts_key`, `Name`, `fieldOf`, `useSend`, `titleRef` de `Screen`, `SignInLink`, `ButtonLink`, `getMe`. Toutes existent, avec la bonne signature.
- [x] Aucune valeur plausible mais fausse. Le maximum de 200 caractères est le même dans `config.py` et sur la route.
- [x] **Empreinte** : SHA-256 simple, sans clé, lue dans `used_install_codes`. Rien n'est gardé dans la mémoire du processus. La valeur en base est bien le SHA-256 du code. Le point 1 de la revue des tests est donc clos par lecture et par essai.
- [x] **Qui est administrateur** : une seule fonction, `is_admin`, lue par `comment`, `read_removal`, `_admin`, `read_profile` et `is_last_admin`.
- [x] `ADMIN_GOOGLE_IDS` : il n'en reste que le test gelé d'AC7, qui prouve qu'elle est ignorée, et des documents qui racontent l'histoire.

## Rules compliance
- [x] Règles des zones `api`, `api-routes`, `api-services`, `api-store` et `web` : contrôles des fichiers de règles relancés, rien dans les fichiers de la story.
- [x] `docs/review-rules.md` : absent.
- [x] ADR 80, 145, 159 et 161 respectés. D-166 est `proposed` et le code la suit. **Elle attend l'accord de la personne** : à dire dans la PR.
- [x] Outils du profil seulement (Playwright).
- [x] Design : aucun composant ni token ajouté. Les 14 textes de chaque langue sont, mot pour mot, dans `design.md`.

## Tests
- [x] `docs/verif/` ne contient que le relevé `.md`.
- [x] Relevé à jour : `git diff --quiet c12e0fcf… HEAD -- . ':(exclude)docs'`, code 0, statut `complete`, tous les codes à 0. Repris sans relancer : `make check` (1005 tests API, 69 site, types, build), `make test-turso` (1005), `make test-stack` (32). `ztp-gate` n'est pas installé : contrôles faits à la main.
- [x] Gel tenu : diff vide entre 91e4fa1 et HEAD sur les trois fichiers gelés.
- [x] Un test par critère, AC1 à AC10. 18 tests sur 25. Aucun test de composant, aucun scénario de navigateur de plus.
- [x] Neutralisation, dans une copie hors du dépôt. Départ : 148 tests verts dans neuf fichiers.

| Règle retirée ou changée | Rouges |
| --- | --- |
| **Vérifier l'usage du code dans la transaction qui écrit** (le point central) | 1 |
| Refuser un code déjà utilisé | 6 |
| Refuser un code faux | 3 |
| Marquer le code comme utilisé | 6 |
| Revérifier la suppression en cours dans la transaction | 1 |
| Revérifier « déjà administrateur » dans la transaction | **0** (F1) |
| « Déjà administrateur » à la première lecture | 1 |
| Compte changé dans un autre onglet | 2 |
| Compter les essais | 1 |
| Enlever les espaces autour | 2 |
| Empreinte sans clé (une clé tirée du secret ajoutée) | 2 |
| Dernier administrateur : ignorer un compte qui part, un compte effacé | 1, 1 |
| Champ vide et aucun code configuré | 1 |
| Production : code faible, code égal à un autre secret | 2, 2 |
| `is_admin` toujours vrai | 18 |
| `last_admin` toujours faux | 3 |
| Demi-caractère | 1 |

  Copie comparée au dépôt après les essais : identique. Le dépôt n'a jamais été modifié.
- [x] Aucun test devenu inutile. Les trois cas d'`ADMIN_GOOGLE_IDS` sont partis avec la règle.

## Regressions
- [x] Modération : les assertions des tests à plusieurs administrateurs n'ont pas changé, seule la façon de donner le rôle.
- [x] Connexion et mot de passe retapé : `_count_attempt` n'a que son commentaire de changé.
- [x] Suppression du compte : rien ne change pour un compte ordinaire. Le rôle part même quand la ligne `users` reste en attente d'un nouveau créateur (essayé dans la copie).
- [x] `docker-compose.yml` : sans variable, le code public ; `INSTALL_CODE=` vide, personne ; une valeur, celle-là. Le code public est refusé en production.

## Contrôle de sécurité

| Sujet | Constat | Preuve |
| --- | --- | --- |
| Même code envoyé par 15 comptes ensemble | 1 réussite, 14 refus identiques | API lancée, SQLite |
| Réponses envoyées 12 fois par l'administrateur | 12 fois `already_admin`, code non regardé | API lancée |
| Faux, vide, déjà utilisé, absent | Même statut, même corps, mêmes en-têtes | API lancée, test AC3 |
| Savoir si un code est configuré | Rien dans `/api/instance`, ni dans la page, ni dans les refus. Les deux contrôles sont toujours faits, avec la même requête | API lancée, lecture |
| Entrées étranges (absent, nul, objet, liste, caractère nul, accents) | 422, jamais de 500 | API lancée |
| Autre site, ou sans `Origin` | 403. `GET` : 405 | API lancée |
| Base et journaux au niveau `debug` | Code lisible nulle part | Recherche dans les fichiers |
| Navigateur | Aucun code dans les 313 adresses demandées ni dans le stockage. Sans JavaScript, il ne va pas dans l'adresse | Chromium |
| Turso | Même transaction, verrou pris au début | Lecture, et relevé `make test-turso` |

## Écrans regardés

Build de production sur 127.0.0.1:3149, API sur 8149, base jetable. Parcourus : les trois formes, code faux, trop long, sans réseau, bloqué, compte changé, session fermée, réussite par double clic, retour plus tard, modération ouverte, avertissement sur la page et dans la fenêtre, compte ordinaire.

À 320 px avec un pseudonyme de 30 caractères, à 375 et à 1024 px, en français et en anglais, et le formulaire dans les six thèmes. Conformes au design, sauf F2. Axe ne signale rien, aucun défilement horizontal, aucune erreur de page.

## Les trois points notés par l'implémenteur

- **Pseudonyme accepté gardé par l'écran** : bon choix. L'écran n'annonce le rôle que pour le compte qui l'a reçu.
- **Ajouts au guide** : utiles et vrais dans le code. Les deux requêtes ont été essayées sur une base SQLite : elles listent le bon compte, et le retrait compte tout de suite. Il manque une fin : F3.
- **Focus perdu quand la session se ferme ailleurs** : vrai défaut, petit : F2.

## Findings

- **F1** — minor — `api/tests/services/test_administrators.py:123` — le test dit vérifier un formulaire envoyé deux fois, quand le rôle arrive entre la première lecture et la transaction. Il ne le fait pas : l'aide `become` lit d'abord le profil, et cette lecture consomme la fausse réponse prévue pour la première. Le contrôle dans la transaction peut disparaître sans qu'aucun test ne rougisse. **Le code est juste** : essayé dans la copie en appelant `become_admin` directement, il répond `already_admin`, et sans le contrôle ce test corrigé échoue sur une erreur de base. L'effet d'un oubli serait une erreur 500, pas un code perdu. À corriger : appeler `become_admin` directement à cet endroit. — open
- **F2** — minor — `web/app/me/administrator/administrator-screen.tsx:67` — quand la session a été fermée dans un autre onglet, le formulaire laisse place à la forme 1. Le focus tombe sur `body` et rien n'est annoncé : au lecteur d'écran, le bouton semble n'avoir rien fait. L'écran reste clair pour qui le voit. À corriger : donner le focus au titre. — open
- **F3** — minor — `docs/deployment.md`, étape 6 — « Un code tout neuf est refusé ? » s'arrête après le retrait du rôle. Il ne dit pas de créer ensuite un nouveau code, sans quoi la personne reste sans administrateur. Et dans ce cas la variable existe encore : la commande de l'étape 4 a besoin de `--force`, d'après l'aide de Vercel 69.6.0. De plus, `vercel env rm INSTALL_CODE production` est une forme ancienne, acceptée avec un avertissement ; la forme actuelle est `--environment production`. — open
- **F4** — minor — `api/src/learning_app_api/config.py:216` — `INSTALL_CODE` est nettoyé des espaces autour, pas `SESSION_SECRET` ni `CRON_SECRET`. La même valeur avec un retour à la ligne dans l'autre variable passe donc le contrôle « doit être différent » (essayé). Le guide enlève ce retour à la ligne, donc le cas demande deux erreurs à la fois. À corriger : comparer les valeurs nettoyées. — open
- **F5** — minor — `api/src/learning_app_api/config.py`, commentaire de `sign_in_attempts` — il ne dit pas que ces deux réglages servent aussi au code d'installation, alors que `.env.example` et l'architecture le disent. — open

## Not verified

| Quoi | Pourquoi | Geste à faire |
| --- | --- | --- |
| `moderation.spec.ts` et `account-deletion.spec.ts` sur ce commit | Ils passent au ship | `make test-e2e` avec les filtres du plan |
| Commandes de Vercel sur un vrai projet : saisie du code, retrait, « Redeploy », « Instant Rollback » | Aucun compte ici. Seuls l'aide et le code de l'outil ont été lus | Suivre les étapes 4 et 6 au premier déploiement, et noter ce qui diffère |
| Les deux requêtes `turso db shell` | Essayées sur SQLite, pas sur Turso | Lancer celle qui liste, après avoir nommé le premier administrateur |
| Deux processus sur Turso | Un seul processus ici, sur SQLite | Après la mise en ligne, envoyer le même code depuis deux comptes en même temps |
| Durée des réponses | Non mesurée. Par lecture, le travail est le même dans tous les cas | — |
| Gestionnaire de mots de passe | Aucun ici | Saisir le code et vérifier qu'il ne propose pas de remplacer le mot de passe du compte |
| Lecteur d'écran, Safari, Firefox | Seul Chromium a servi | VoiceOver dans Safari : un code faux, puis le bon |
| `make security` | Il tourne en CI | Lire son résultat sur la PR |

Commandes à `—` dans `AGENTS.local.md`, donc non lancées : `Deploy`, `Smoke test`, `Rollback`, `Secret scan`.

Nettoyage : les deux serveurs sont arrêtés, la copie, la base et les captures sont supprimées, `git status` est propre.

## Verdict
Max severity: minor
Ship allowed: yes
