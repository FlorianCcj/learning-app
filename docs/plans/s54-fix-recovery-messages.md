---
validated: yes
track: flow
---
# Plan — s54-fix-recovery-messages (flow)

Branch: `feature/s54-fix-recovery-messages`. Source : `docs/tickets/s54-fix-recovery-messages.md`. Faits lus sur `f2be251`.

## Target story

Cinq défauts du site autour des codes de secours : #73, #74, #76, #77, #78. Critères AC1 à AC5 : le ticket.

## Verified facts

**Prémisses, toutes vraies, sauf une :** l'issue 76 dit que le test du navigateur est gelé. `docs/tests/s48-recovery-codes.md` ne gèle que `test_recovery_codes.py` et `test_recovery_routes.py`. `e2e/tests/recovery-codes.spec.ts` peut changer.

| Fait | Où |
|---|---|
| Les deux pages ne lisent que l'instance, jamais qui je suis | `web/app/sign-in/new/page.tsx:14`, `web/app/sign-in/recovery/page.tsx:12` |
| `getMe()` rend `profile`, `null` sans compte ; `profile.has_password` dit s'il y a un mot de passe | `web/app/decks/data.ts:135`, employé ainsi dans `web/app/me/profile/recovery-codes/page.tsx:12-14` |
| Après l'envoi, `CodesScreen` remplace tout l'écran, par l'état du composant : un rechargement le perd | `sign-up-screen.tsx:24`, `recovery-screen.tsx:26` |
| L'API lit un code sans espace, tiret ni tabulation, en majuscules, avec 16 caractères exactement | `api/src/learning_app_api/domain/codes.py:20` |
| Au-delà de 100 caractères, `invalid_request`. Un test gelé l'attend | `routes/auth.py:41,90` |
| Un champ d'une ligne retire les retours à la ligne d'un texte collé : la série arrive en un seul bloc | comportement du navigateur, à constater |
| `fieldOf(refusal, ["password"])` choisit le champ par le début du code, `<champ>_` | `web/lib/api/refusal.ts`, `recovery-screen.tsx:70,78` |
| `unanswered(refusal, code)` change le texte de `network` et `unexpected`, et garde le vrai code affiché | `web/lib/api/refusal.ts`, déjà employé par `recovery-screen.tsx:73` |
| `sign-up-form.tsx` rend le refus tel quel | `web/app/sign-in/new/sign-up-form.tsx`, fin de `useSend` |
| `ERROR_CODES` et `Errors` doivent avoir les mêmes codes ; français et anglais, les mêmes clés | `refusal.test.ts`, `messages.test.ts` |
| La copie joint les codes par des retours à la ligne ; « Codes copiés » est dans une zone `role="status"` invisible | `web/components/account/recovery-codes.tsx:25,49` |
| Le bloc des codes sert aussi dans le profil et après un changement de mot de passe | `account-codes.tsx`, `password-form.tsx` |
| Le scénario existant compare toute la copie aux codes, puis se sert de `copied[3]` | `e2e/tests/recovery-codes.spec.ts:26,38` |

## Open questions

Aucune qui bloque. Un onglet libéré par un vrai téléphone n'est pas essayé : seul le rechargement l'est.

## Escalation check

Migration : non · nouvel écran : non · droit : non · contrat d'API : non · dépendance : non.

## Décisions

| Sujet | Choix | Pourquoi |
|---|---|---|
| Déjà connecté (#73) | Les deux pages lisent aussi `getMe()` et passent `signedIn` à leur écran : `profile?.has_password === true`. Un composant commun dans `web/components/account/`, avec `Message` (`note`) et un lien « Mes codes de secours » vers `/me/profile/recovery-codes`. En haut, avant le texte d'introduction | Un compte sans mot de passe n'a pas de codes : pas de message. Pas de redirection : on peut être connecté et avoir oublié son mot de passe |
| Forme du code (#74) | Une fonction pure, `web/lib/recovery-code.ts` : ce qui est tapé contient exactement 16 lettres ou chiffres, sans regarder le reste. Vérifiée avant l'envoi. Code d'erreur du site : `recovery_code_invalid` | **Jamais plus stricte que l'API** : un bon code avec un tiret typographique passe, et l'API répond comme aujourd'hui (#75). Le site n'a pas à connaître l'alphabet |
| Champ en erreur (#74) | `fieldOf(refusal, ["password", "recovery_code"])`, l'erreur sous le champ, le curseur dedans | `recovery_wrong` et `recovery_unanswered` ne commencent pas par `recovery_code_` : ils restent en haut |
| Copie (#76) | Première ligne « {app}, codes de secours », avec `App.name` ou la clé qui porte ce nom, puis un code par ligne | Décidé par la personne. Elle ne nomme pas le compte ; le commentaire du code le dit |
| Après la copie (#76) | Le texte s'affiche sous le bouton, dans la zone `role="status"`, avec « Codes copiés » toujours dit aux lecteurs d'écran. Il part si une nouvelle copie échoue. Vide, la zone ne laisse pas de trou | Un seul endroit, donc les trois écrans changent |
| Mot de passe oublié (#77) | Les deux textes. Celui du bas prend la taille et la couleur ordinaires | |
| Inscription (#78) | `return unanswered(refusal, "sign_up_unanswered")`. Le lien « Se connecter » existe déjà sous le formulaire | Même traitement que « Mot de passe oublié » |

### Textes, validés le 2026-12-24

| Clé | Français | Anglais |
|---|---|---|
| `RecoveryCodes.signedIn` (nouvelle) | Vous êtes déjà connecté. Vos codes de secours sont dans « Mon profil ». | You are already signed in. Your recovery codes are in “My profile”. |
| `Errors.recovery_code_invalid` (nouvelle) | Un seul code à la fois : 16 lettres et chiffres. | One code at a time: 16 letters and digits. |
| `RecoveryCodes.copyTitle` (nouvelle) | {app}, codes de secours | {app}, recovery codes |
| `RecoveryCodes.pasteNow` (nouvelle) | Collez-les maintenant là où vous les retrouverez : gestionnaire de mots de passe, note protégée, ou papier. | Paste them now where you will find them again: a password manager, a locked note, or paper. |
| `RecoveryCodes.aboutForgotten` | Donnez un des codes de secours reçus à la création de votre compte, et choisissez un nouveau mot de passe. Vos autres appareils seront déconnectés. | Enter one of the recovery codes you got when you created your account, and choose a new password. Your other devices will be signed out. |
| `RecoveryCodes.noCode` | Vous n'avez plus de code ? L'app n'envoie pas d'e-mail : sans code ni mot de passe, personne ne peut rouvrir votre compte. | No code left? The app does not send emails: without a code or your password, nobody can reopen your account. |
| `Errors.sign_up_unanswered` (nouvelle) | La réponse n'est pas arrivée. Votre compte est peut-être déjà créé : essayez de vous connecter. | The answer did not arrive. Your account may already be created: try to sign in. |

## Tasks (ordered)

1. [x] **Tests d'acceptation**, dans `e2e/tests/recovery-messages.spec.ts`. Rouges sur leur assertion, relus, gelés, commités seuls.
2. [x] #73 — `fix(accounts): say one is already signed in after a reload [#73]` → AC1
3. [x] #74 — `fix(accounts): say under the field that one code is expected [#74]` → AC2, et le test de la forme
4. [x] #76 — `fix(accounts): tell to paste the copied codes, and name the app [#76]` → AC3, et `recovery-codes.spec.ts:26` adapté
5. [x] #77 — `fix(accounts): say where the codes come from and that no email is sent [#77]` → AC4, `UI check`
6. [x] #78 — `fix(accounts): say the account may exist when the answer is lost [#78]` → AC5. Puis les documents, dans un commit `docs` à part

**Documents** : `docs/stories.md` (prochain numéro libre : s55 ; `s30` et `s54` sont pris par des corrections) ; une note datée en tête de `docs/designs/s48-recovery-codes/design.md`, qui dit ce que s54 change et renvoie à ce plan. Le ticket et le plan partent dans ce commit `docs`.

## Run interdicts

- `api/`, `web/lib/api/openapi.json` et `schema.ts` : diff vide. Aucun test gelé de s46 à s52 modifié.
- La limite de 100 caractères de l'API ne bouge pas. `unanswered` et `attempt` non plus.
- Aucun composant de `web/components/ui`, token, paquet ou réglage nouveau.
- Aucun code de secours, pseudonyme ni adresse dans l'adresse de la page, le stockage du navigateur ou la console.
- Ne pas corriger #75, #83, #88 au passage. Ne fermer aucune issue. `AGENTS.md` et `AGENTS.local.md` inchangés.
- Ne lire ni copier aucun `.env`.

## The point everything turns on

**Le contrôle de forme ne doit jamais refuser un code que l'API aurait accepté.** Sinon une personne perd l'accès à son compte pour une raison d'affichage. À comparer avec `read_code` (`domain/codes.py`) : minuscules, espaces, sans tirets, tabulations.

Ailleurs, ce plan peut se tromper sur : le message « déjà connecté » montré à une personne sans compte, ou pendant que les codes s'affichent ; la réponse perdue simulée sans que le compte soit vraiment créé, ce qui ne prouverait rien.

## Files touched

`web/app/sign-in/new/{page,sign-up-screen,sign-up-form}.tsx`, `web/app/sign-in/recovery/{page,recovery-screen}.tsx`, `web/components/account/{recovery-codes,signed-in-notice}.tsx`, `web/lib/{recovery-code,recovery-code.test}.ts`, `web/lib/api/refusal.ts`, `web/messages/{fr,en}.json`, `e2e/tests/{recovery-messages,recovery-codes}.spec.ts`, les documents ci-dessus.

## Acceptance tests

| Criterion | Test (file › name) | Layer |
|---|---|---|
| AC1 | `e2e/tests/recovery-messages.spec.ts` › `AC1 …` | navigateur |
| AC2 | `e2e/tests/recovery-messages.spec.ts` › `AC2 …` | navigateur |
| AC3 | `e2e/tests/recovery-messages.spec.ts` › `AC3 …` | navigateur |
| AC4 | `UI check` : « Mot de passe oublié », français et anglais | écran |
| AC5 | `e2e/tests/recovery-messages.spec.ts` › `AC5 …` | navigateur |

- **AC1** : sans compte, les deux pages n'ont pas le message. Je m'inscris, je recharge pendant que les codes sont affichés : le message et le lien, qui mène à la page des codes. De même sur « Mot de passe oublié ».
- **AC2** : la vraie série copiée, collée dans le champ ; un code coupé ; deux codes ; rien. Chaque fois : l'erreur est la description du champ, le champ a le focus, et **aucune demande** ne part vers `/api/auth/recovery`. À la fin, un code de la série, en minuscules et avec des espaces, ouvre le compte : le contrôle n'est pas trop strict.
- **AC3** : première ligne exacte, puis les codes de l'écran, dans l'ordre. Ni le pseudonyme ni l'adresse dans la copie. Le texte apparaît après la copie, pas avant.
- **AC5** : la demande atteint l'API, puis la réponse est coupée. L'écran dit le nouveau texte avec `network`, et pas « Rien n'est enregistré ». **Témoin** : le compte existe, on s'y connecte avec le même mot de passe.

## Test strategy

**5 sur 25** : quatre dans le navigateur, un dans `node --test`.

| Règle | Test |
|---|---|
| Forme : 16 lettres ou chiffres, quels que soient la casse et les séparateurs, tiret typographique et espace insécable compris ; ni 15, ni 17, ni deux codes, ni la copie entière, ni rien | `web/lib/recovery-code.test.ts` |

- **Quatre scénarios et non un seul** : ce sont cinq défauts indépendants, et `node --test` n'affiche aucun composant ici. Aucune autre couche ne voit ces écrans. Aucun ne répète le parcours de `recovery-codes.spec.ts`.
- **`UI check`** : les deux pages et le bloc des codes, dans les trois écrans où il sert, en français et en anglais, six thèmes, 320 et 375 px, clavier.
- À la fin de l'exécution : `make check`, une fois. Pas de `make test-turso` ni de `make test-stack` : ni l'API, ni Docker ne changent.
- Au ship : `make test-e2e` avec `"tests/recovery-messages\.spec\.ts"`, `"tests/recovery-codes\.spec\.ts"`, `"tests/password\.spec\.ts"` et `"tests/change-password\.spec\.ts"`.
- **Non vérifié ici** : Safari, Firefox, un vrai téléphone, un lecteur d'écran.

## Definition of Done

- Cinq critères tenus, tests gelés non modifiés, un commit par issue.
- `make check` vert, inscrit dans `docs/verif/s54-fix-recovery-messages.md`.
- La PR nomme les cinq issues avec `Closes`. Elle vise `dev`, donc GitHub ne les ferme pas seul.
- Revue passée, puis fusion par rebase (accord donné par la personne le 2026-12-24).
