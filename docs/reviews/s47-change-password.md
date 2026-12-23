# Review — Story s47-change-password

> Fresh-context review. Each issue classified: critical / major / minor.
> Diff reviewed: `git diff ebfd2caf30a4b2188282f913aa75377703756ab3...2ccbfb6c2b626ed8280bc4d982c109db170c07dc`, la story entière.

Review status: complete
Reviewed head: 2ccbfb6c2b626ed8280bc4d982c109db170c07dc
Review scope: story
Critical fixes used: 0 / 2
Major fixes used: 0 / 1
Fix action: review

## Fix history

| Attempt | Trigger | Before | After | Status | Duration / evidence |
| --- | --- | --- | --- | --- | --- |
| 1 | personne (F1 et F2, mineurs) | 2ccbfb6c2b626ed8280bc4d982c109db170c07dc | — | started | 2026-12-23 |

Demandé par la personne le 2026-12-23 : corriger F1 et F2 avant la PR. F3 attend un essai avec un vrai gestionnaire de mots de passe. Aucun constat critique ni majeur n'a déclenché cette correction : elle ne compte dans aucun des deux budgets.

Pour F2, l'interdit du plan sur `web/lib/review/` est levé pour une seule chose : retenir l'envoi des notes pendant le changement. Une note partie avec l'ancienne session et arrivée après le changement serait refusée, puis perdue. F14 de s46 reste à part.

## Plan compliance
- [x] Les huit tâches sont dans le diff, et rien d'important en plus. Un seul ajout que le plan n'annonçait pas : `test_a_refusal_says_how_long_to_wait` vérifie aussi `Retry-After` pour le nouveau blocage. Il est utile et ne compte pas comme un test de plus.
- [x] Interdits, vérifiés un par un :

| Interdit | Constat |
| --- | --- |
| Migration, paquet, réglage | Aucun. `config.py` et `.env.example` ne changent que de commentaire |
| Tests gelés de s46 | Diff vide sur les quatre fichiers |
| Réponses de la connexion | `sign_in_with_password` n'est pas modifiée. La clé de son compteur est la même qu'avant : les blocages en cours survivent à la mise à jour |
| `web/lib/review/` | Non touché |
| Rien de s48 à s53 | Respecté |
| `hash_password` et `matches` hors transaction | Respecté, par lecture |
| Aucun mot de passe dans un journal ou une réponse | Respecté, API et site lancés |
| Aucun `.env` | Seul `.env.example` est dans le diff |

- [x] Risque accepté dans le plan (une session ouverte peut bloquer le changement) : le code et `docs/architecture.md` le disent dans les mêmes termes.

## Anti-hallucination
- [x] Références ouvertes et exécutées : `require_account`, `open_session`, `set_cookie`, `find_count`, `count_again`, `forget_count`, `fieldOf`, `refused`, `useSend`, `ratings.retry`, `password_sign_in`, `password_min_chars`. `sign_out_everywhere` n'a plus d'appel à son ancienne place.
- [ ] Logique plausible mais fausse : F1, une erreur sans contenu est prise pour une réussite.
- [ ] Le code fait ce qu'il dit : F2, des notes en attente peuvent retarder ou empêcher le changement, contrairement au plan.

## Rules compliance
- [x] Règles des zones `api`, `api-routes`, `api-services`, `api-store` et `web` : route mince, une transaction pour écrire, aucun SQL hors de `store`, aucun champ fait à la main, erreurs par `useErrorText`, textes dans les deux langues.
- [x] `docs/review-rules.md` : absent.
- [x] ADR 159, 160, 163 et 164 respectés. Le remplacement des codes de secours et des questions (D-160) vient avec s48 et s53, comme prévu.
- [x] Outils du profil seulement (Playwright).
- [x] Design : composants existants, aucun token ajouté, écrans conformes à `design.md`. Pas de message de réussite dans le système de design : le manque est signalé, pas comblé.

## Tests
- [x] `docs/verif/` ne contient que des `.md`.
- [x] Relevé à jour : `Tree:` égale `git rev-parse 'HEAD^{tree}'` (`be2a17e0…`), statut `complete`. Repris sans relancer : `make check` (960 tests API, 67 site, types, build) et `make test-turso` (960). `ztp-gate` n'est pas installé : ses contrôles ont été faits à la main.
- [x] Gel tenu : `git diff --exit-code 5f1d280 HEAD` sur les deux fichiers gelés, code 0.
- [x] Un test par critère, AC1 à AC6, nommé par son numéro. 12 tests pour un budget de 25. Aucun test de composant.
- [x] Neutralisation, dans une copie hors du dépôt. Départ : 17 tests verts dans les quatre fichiers.

| Règle retirée ou changée | Rouges |
| --- | --- |
| Relire l'empreinte au moment d'écrire (le point central du plan) | 1 |
| Fermer les sessions | 2 |
| Ne fermer que celles de la personne | 1 |
| Vérifier le mot de passe actuel | 3 |
| Compter les essais | 3 |
| Les compter avant la vérification | 2 |
| Oublier les essais après le bon mot de passe | 1 |
| Un compteur par personne | 1 |
| Un compteur à part de la connexion | 4 |
| Vérifier la longueur du nouveau | 1 |
| Donner le cookie neuf | 2 |
| Fermer la porte en mode `google` et `off` | 2 |
| Refuser un compte sans mot de passe | 1 |
| Exiger un compte | 1 |
| Lire `has_password` au lieu de sa valeur par défaut | 1 |

  Copie restaurée (`git diff --exit-code` à 0). Le dépôt n'a jamais été modifié : `git status` propre avant ce rapport.
- [x] Aucun test devenu inutile.

## Regressions
- [x] Suppression de compte : même fonction, déplacée, seul appelant mis à jour.
- [x] Connexion et inscription : le champ partagé garde nom, libellé et case par défaut ; captures regardées par l'implémenteur, code relu ici.
- [x] Texte `account_required` : il peut s'afficher sur tout écran qui écrit, et l'écran de partage le montre à côté du lien de connexion. Le nouveau texte y convient. Aucun test ne cite l'ancien.

## Contrôle de sécurité

| Sujet | Constat | Preuve |
| --- | --- | --- |
| Essais envoyés ensemble | 30 mauvais mots de passe en parallèle : 5 vérifiés, 25 bloqués | API, base jetable |
| Changements envoyés ensemble | 5 bons en parallèle : un seul passe | API, base jetable |
| Ordre des refus | Nouveau mal formé, compte, mot de passe absent, blocage, actuel faux : les trois premiers ne coûtent pas d'essai | Lecture, tests |
| Sessions | Toutes fermées, celle de l'appareil comprise ; une neuve, dans la même transaction | Tests, neutralisation |
| Cookie | `HttpOnly`, `SameSite=Lax`, `Secure` en https | API lancée |
| Demande venue d'un autre site | 403 `wrong_origin` | API |
| Entrées mal formées, trop longues, demi-caractère Unicode | 422 `invalid_request` ou refus normal, jamais de 500, rien de répété | API |
| Journaux | Aucun mot de passe, API en mode `debug` et site | API et site lancés |
| Session sans compte, faux Google, compte en suppression | Refusés. Sans compte ou avec le faux Google, la page renvoie vers « Moi » ou « Mon profil » | Tests, Chromium ; par lecture seulement pour un compte en suppression reconnecté |

Fonction reprise par s48, s51 et s53, sans constat ici : `confirm_password` compte aussi les bons mots de passe, et seul `confirmed_account` remet le compteur à zéro. Une story qui n'écrit rien, comme revoir ses codes (s48, AC4), doit l'appeler aussi. Sinon la personne se bloque au sixième bon essai. À écrire dans le plan de s48.

## Une personne en difficulté

Essayé dans Chromium, sur le build du relevé et une base jetable.

| Cas | Constat |
| --- | --- |
| Double clic | Un seul envoi |
| Clavier | Ordre logique, Entrée envoie, le curseur va au champ refusé, relié à son erreur, et la saisie reste |
| Deux onglets | Le second garde le compte ; l'ancien mot de passe y est refusé avec le bon message |
| Changé depuis un autre appareil, formulaire ouvert ici | « Connectez-vous à votre compte », puis renvoi vers « Moi » |
| Réponse perdue | L'écran dit « Rien n'est enregistré », ce qui peut être faux. Limite écrite et acceptée au design |
| Notes en attente | F2 |
| 320 × 568 px | Le résultat commence en bas de l'écran, en partie coupé : lisible en descendant |

## Findings

- **F1 — minor — `web/lib/api/refusal.ts:162` (`refused`), vu par `web/app/me/profile/password/password-form.tsx` — open, déjà sur `dev`.**
  Une erreur HTTP sans contenu est prise pour une réussite : la bibliothèque rend alors une erreur vide, et `refused` ne regarde pas le statut. L'écran dit « Votre mot de passe est changé. Vos autres appareils sont déconnectés » alors que rien n'a changé.
  *Preuve*, dans Chromium : réponses 502, 504 et 403 vides, réussite annoncée ; 500 et 503 avec un texte, erreur affichée. Une réponse 502 vide traverse le site telle quelle.
  *Pourquoi mineur* : ni l'API ni le site n'en produisent dans ce qui a été essayé, API arrêtée comprise ; il faut un intermédiaire. Si Vercel en envoie, c'est un majeur. La fonction sert à 46 endroits, mais s47 est le premier où croire à tort à une réussite laisse quelqu'un dans le compte.
  *Correction* : dans `refused`, juger sur `response.ok`, avec un cas dans `refusal.test.ts`. Le test actuel de la 502 donne `error: {}`, que la bibliothèque ne rend pas pour une réponse vide.

- **F2 — minor — `web/app/me/profile/password/password-form.tsx:28` — open, nouveau.**
  Le changement attend l'envoi de toutes les notes en attente, une par une. Le plan dit qu'elles ne doivent pas empêcher de se protéger.
  *Preuve*, dans Chromium : 60 notes à 0,3 s chacune, le changement part après 19 s, et rien sur le formulaire ne le dit ; 320 notes, elles épuisent la limite d'écritures par minute et le changement est refusé (`too_many_requests`). Une personne peut quitter la page en croyant avoir changé. Rare : les notes partent d'elles-mêmes à l'ouverture de chaque écran.
  *Correction* : n'attendre que l'envoi en cours, ou borner l'attente. Les autres notes partent très bien après, avec la session neuve.

- **F3 — minor — `web/app/me/profile/password/password-form.tsx:46` — open, nouveau, déduit et non essayé.**
  Le formulaire ne dit pas à quel compte appartient le mot de passe : aucun champ `autocomplete="username"`, même caché, alors que la connexion et l'inscription en ont un. Avec deux comptes sur le même site, un gestionnaire peut mettre à jour la mauvaise fiche, ou en créer une sans nom.
  *Correction* : essayer d'abord avec un vrai gestionnaire. S'il se trompe, ajouter le pseudonyme dans un champ caché.

Repris de s46, hors de cette story : F14, les notes en attente d'un appareil déconnecté sont perdues. s47 rend ce cas plus courant, comme prévu. Le plan le renvoie à une issue à part : aucune n'a été trouvée sur GitHub. À ouvrir avant ou avec la PR.

## Not verified
- **Tests du navigateur** (`make test-e2e`) : prévus au ship. Le scénario neuf a été lu, pas relancé ; le relevé le donne vert seul.
- **Build de production** : pris du relevé.
- **Vercel** : ses réponses d'erreur (F1), la durée des deux calculs d'empreinte, le cookie `Secure`. Au premier déploiement, changer son mot de passe avec deux appareils connectés.
- **Turso** : pris du relevé. Les essais en parallèle ont été faits sur SQLite seulement.
- **Six thèmes** : six captures regardées sur 133, dans deux thèmes ; le reste est repris de l'implémenteur.
- **Non lancés** : `make test-stack`, `make security` (CI). `Secret scan`, `Deploy`, `Smoke test` et `Rollback` valent `—`.
- **À faire par une personne** :
  1. Changer son mot de passe avec un gestionnaire (Trousseau, 1Password ou Bitwarden) et deux comptes enregistrés : la bonne fiche est-elle mise à jour ?
  2. Le faire dans Safari sur un iPhone et dans Firefox : le résultat se voit-il, clavier ouvert ?
  3. L'écouter avec VoiceOver : le refus sous un champ, puis la réussite.
  4. Noter trois cartes en mode avion, revenir en ligne, changer aussitôt : les notes sont-elles comptées ?

## Verdict
Max severity: minor
Ship allowed: yes
