# Review — Story s48-recovery-codes

> Fresh-context review. Each issue classified: critical / major / minor.
> Diff reviewed: `git diff origin/dev...HEAD` = `ab6305ba007b7dd3c5d12836ce294ed4a3299008...6bab47193298e7e5bab9634b1da5c6f6af663e9c`, la story entière.

Review status: complete
Reviewed head: 6bab47193298e7e5bab9634b1da5c6f6af663e9c
Review scope: story

## Fix history

| Attempt | Trigger | Before | After | Status | Duration / evidence |
| --- | --- | --- | --- | --- | --- |

Critical fixes used: 0 / 2
Major fixes used: 0 / 1
Fix action: none

## Plan compliance
- [x] Les dix tâches sont dans le diff, rien en plus. L'ordre du « point central » est respecté : longueur du mot de passe, calcul lent, puis une seule transaction d'écriture qui trouve, vérifie et remplace.
- [x] Interdits, vérifiés un par un :

| Interdit | Constat |
| --- | --- |
| Tests gelés de s46 et s47, et leurs deux documents | Diff vide |
| 204 du changement, `Profile`, réponse et compteurs de la connexion | Inchangés |
| Aucun paquet, aucune table ni colonne modifiée | Respecté. `0028` ajoute une table, et `downgrade()` la retire |
| `hash_password` et `matches` hors de `database.write()` | Respecté, par lecture |
| Aucun code ni mot de passe dans une adresse, un journal, une erreur, le stockage du navigateur | Respecté, vérifié app lancée |
| Ne pas dire « illisibles » ni « pas de codes » sur « Mot de passe oublié » | Respecté : un seul message |
| Rien de s53, pas de notification | Respecté |
| Aucun `.env` | Seul `.env.example` est dans le diff |

## Anti-hallucination
- [x] Références ouvertes et exécutées : `Fernet`, `InvalidToken`, `Context.key_for`, `session.merge`, `sign_out_everywhere`, `forget_password_checks`, `confirmed_account`, `onNavigate` de `Link`, `useAction`, `ratings.hold`, `shownCode`. L'ancien module `domain/groups/codes.py` n'est plus cité par le code.
- [x] Aucune valeur plausible mais fausse trouvée. 31^16 fait bien environ 79 bits. Les quatre réponses qui portent des codes disent `no-store`.
- [x] Le code fait ce qu'il dit, sauf un détail de focus (F2).

## Rules compliance
- [x] Règles des zones `api`, `api-routes`, `api-services`, `api-store` et `web` : contrôles des fichiers de règles relancés, rien dans les fichiers de la story.
- [x] `docs/review-rules.md` : absent.
- [x] ADR 159, 160, 163 et 164 respectés. D-165 est `proposed` et le code la suit. **Elle attend l'accord de la personne** : à dire dans la PR.
- [x] Outils du profil seulement (Playwright).
- [x] Design : `web/components/ui` inchangé, aucun token ajouté. Les 36 textes nouveaux ou changés de chaque langue sont tous, mot pour mot, dans `design.md`.

## Tests
- [x] `docs/verif/` ne contient que le relevé `.md`.
- [x] Relevé à jour : `git diff --quiet 4310ac30… HEAD -- . ':(exclude)docs'`, code 0, statut `complete`, tous les codes à 0. Repris sans relancer : `make check` (985 tests API, 69 site, types, build), `make test-turso` (985), `make test-stack` (32). `ztp-gate` n'est pas installé : contrôles faits à la main.
- [x] Gel tenu : diff vide entre a421ff8 et HEAD sur les deux fichiers gelés.
- [x] Un test par critère, AC1 à AC10. 23 tests sur 25. Aucun test de composant. Un seul scénario de navigateur, qui vérifie des effets.
- [x] Neutralisation, dans une copie hors du dépôt. Départ : 21 tests verts dans les quatre fichiers.

| Règle retirée ou changée | Rouges |
| --- | --- |
| **Vérifier le code dans la transaction qui écrit** (le point central) | 1 |
| Un code faux est refusé | 11 |
| Remplacer les codes avec le mot de passe | 5 |
| Fermer toutes les sessions | 2 |
| Une clé par compte | 1 |
| Même travail pour un compte inconnu | 2 |
| Compteur à part de la connexion | 1 |
| Compter les essais d'un code | 2 |
| `no-store` | 1 |
| Oublier les essais du mot de passe retapé | 1 |
| Reprendre les decks créés sans compte | 1 |
| Vérifier la longueur avant le compte | 2 |
| Relire : passer par `confirmed_account` | 1 (remise à zéro des essais seulement, voir F1) |
| Relire : revérifier l'empreinte au moment de lire | **0** (F1) |
| Renouveler : revérifier l'empreinte au moment d'écrire | **0** (F1) |
| Renouveler : remettre les essais à zéro | **0** (F1) |

  Pour les trois dernières lignes, les tests de s47 sur le changement de mot de passe ont été lancés aussi. Copie restaurée après chaque essai, `api/src` comparé au dépôt : identique. Le dépôt n'a jamais été modifié.
- [x] Aucun test devenu inutile.

## Regressions
- [x] Codes de groupe : même alphabet, même longueur, même lecture.
- [x] Inscription : le départ vers la page demandée passe par « Continuer ». Les deux scénarios de navigateur touchés sont adaptés.
- [x] Connexion : même condition de recherche qu'avant, mise en commun.
- [x] `Screen` : les deux options n'ont pas d'effet sans être données.

## Contrôle de sécurité

| Sujet | Constat | Preuve |
| --- | --- | --- |
| Même code envoyé 20 fois ensemble | 1 réussite, 19 refus | API lancée, SQLite |
| Compte connu ou inconnu | Même statut, même corps, mêmes en-têtes, même nombre de requêtes SQL | API lancée, tests |
| Durée | 400 essais de chaque, mêlés : médianes 16,07 et 15,98 ms, écart-type 1,1 ms. Pas de différence nette | API lancée |
| Entrées étranges (vide, caractère nul, accents, demi-caractère) | Refus, jamais de 500 | API lancée |
| Compte récupéré depuis une session de ce compte | L'ancienne session ne donne plus rien, une neuve est ouverte | API lancée |
| Relire ou renouveler pendant une récupération | Refusé : `current_password_wrong` | Test ajouté dans la copie |
| Page suivante (`destination`) | Autre site ou script : ramené à `/decks` | API lancée |
| Autre site, ou sans `Origin` | 403. `GET` sur les codes : 405 | API lancée |
| Base et journaux | Aucun code lisible dans le fichier de la base ni dans les journaux de l'API | Recherche dans les fichiers |
| Navigateur | Aucun code dans `localStorage`, `sessionStorage`, les cookies lisibles par la page, l'historique ou les 140 adresses demandées | Chromium |
| Bouton « Précédent » | Aucun code ne revient, déconnexion comprise, **avec le cache de retour de Chromium activé** (Playwright le coupe par défaut) | Chromium |
| Compteurs | Pas de compteur par compte pour un code : un tiers ne bloque pas une personne précise | Lecture, tests |
| Compte en cours de suppression, compte Google | Un code connecte et n'annule rien ; un compte Google n'a pas de codes | Lecture, tests |

## Écrans regardés

Build de production sur 127.0.0.1:3048, API sur 8048, base jetable. Parcourus : connexion, inscription et ses codes, mot de passe oublié (refus, trop court, réponse perdue, trop d'essais, réussite), profil, codes dans le compte (mot de passe faux, affichés, copie, fenêtre, renouvellement, réponse perdue, aucun, illisibles), changement de mot de passe (réussite, codes pas reçus).

La plupart à 375 px en français. Les codes d'inscription aussi à 320 et 1024 px, et en anglais dans Cahier sombre et dans Jeu. Conformes au design. Axe ne signale rien sur les onze écrans contrôlés. Aucun défilement horizontal sur les neuf mesurés, 320 px compris.

## Les deux points notés par l'implémenteur

- **Titre de l'onglet** : il reste « Créer un compte » ou « Mot de passe oublié » pendant que la page montre les codes. Petit défaut : F3.
- **Fenêtres de confirmation qui se ferment sous `next dev`** : sans effet sur cette story. `dialog.tsx` et `confirm.tsx` ne sont pas dans le diff, et la fenêtre marche en production, où elle a été utilisée ici. Par lecture, la cause probable est le double montage de React en développement. À mettre dans une issue.

## Findings

- **F1** — minor — `api/tests/services/test_recovery_rules.py` — aucun test ne vérifie que « relire » et « renouveler » contrôlent encore le mot de passe dans leur transaction, ni que renouveler remet les essais à zéro. **Le code est juste** : essayé dans la copie, une récupération survenue entre les deux contrôles donne bien un refus, et sept renouvellements de suite passent. La fonction commune `confirmed_account` est testée par s47, mais seulement par le changement de mot de passe. Si une correction future la contournait ici, une personne qui connaît l'ancien mot de passe pourrait recevoir la nouvelle série, et rien ne deviendrait rouge. À ajouter : un test pour les deux fonctions, et il reste deux places. — open
- **F2** — minor — `web/app/me/profile/password/password-form.tsx:29` — quand le mot de passe est changé mais que les codes n'arrivent pas, le focus tombe sur `body` : le formulaire a disparu et rien ne le reprend. `design.md` demande que le focus aille sur le bloc qui remplace un formulaire. Le message est quand même annoncé (`role="alert"`). À corriger : donner le focus au bouton « Afficher mes nouveaux codes ». — open
- **F3** — minor — `web/components/account/codes-screen.tsx` — le titre de l'onglet ne suit pas le titre de la page (voir plus haut). Il trompe surtout qui passe d'un onglet à l'autre ou utilise un lecteur d'écran. — open
- **F4** — minor — `api/src/learning_app_api/domain/codes.py:22` — un bon code écrit avec un tiret typographique (`–`), ou suivi d'une espace insécable, est refusé comme un code faux. Cela arrive avec un code collé depuis un traitement de texte. Le message ne donne pas la cause, alors que c'est le dernier moyen d'entrer. L'aide du champ dit qu'on peut écrire le code sans tirets, ce qui limite le problème. À corriger : ignorer aussi ces caractères. — open

## Not verified

| Quoi | Pourquoi | Geste à faire |
| --- | --- | --- |
| Les trois fichiers de navigateur, un neuf et deux adaptés | Ils passent au ship | `make test-e2e` avec les filtres du plan |
| Safari et Firefox | Seul Chromium a servi | Dans Safari, sur iPhone : afficher ses codes, copier, aller sur un autre site par la barre d'adresse, revenir. Aucun code ne doit revenir |
| Gestionnaire de mots de passe | Aucun ici | Après « Mot de passe oublié », vérifier qu'il propose d'enregistrer le nouveau mot de passe sous le bon identifiant |
| Lecteur d'écran | Seuls les rôles et le focus ont été lus | VoiceOver sur l'inscription, puis sur le changement de mot de passe |
| Deux processus sur Turso | Un seul processus ici, sur SQLite. Le relevé couvre Turso avec un seul processus | Après la mise en ligne, envoyer deux fois le même code en même temps |
| Durée mesurée depuis Internet | Mesurée en local seulement | Rien à faire : la limite est de 60 essais par minute |
| Les six thèmes sur chaque écran | Trois thèmes regardés ici. Le relevé dit que les six l'ont été | — |
| `make security` | Il tourne en CI | Lire son résultat sur la PR |

Commandes à `—` dans `AGENTS.local.md`, donc non lancées : `Deploy`, `Smoke test`, `Rollback`, `Secret scan`.

Nettoyage : les deux serveurs sont arrêtés, la copie, la base et les captures sont supprimées, `git status` est propre.

## Verdict
Max severity: minor
Ship allowed: yes
