# Research — Story s47-change-password

Code lu sur `dev` à `ebfd2ca`, s46 comprise. `api/…` abrège `api/src/learning_app_api/…`.
« Essayé » : lancé sur l'API réelle, avec une base jetable.

## The five structuring facts

1. **Aucune migration.** L'empreinte (`api/store/tables.py:73`), les sessions (`:83`) et un compteur à clé libre (`:456`) existent déjà.
2. **Le site ne sait pas si un compte a un mot de passe** : `ProfileAnswer` n'en dit rien (`api/routes/me.py:17`). La story suppose que l'écran le sait. Il faut un champ de plus au contrat, qui ne peut pas s'appeler `password` (`api/tests/test_contract.py:18`).
3. **Le compteur et les messages de la connexion ne se reprennent pas tels quels** : la clé est l'identifiant saisi (`api/services/limits.py:83`), et `sign_in_wrong` et `sign_in_blocked` parlent d'identifiant (`web/messages/fr.json:390`, `:393`). Il faut une clé par personne et deux codes neufs.
4. **« Garder la session en cours » a deux lectures** : la même session, ou le même appareil avec une session neuve. Le code en ouvre toujours une neuve à la connexion, « the one the browser had could be known to someone else » (`api/services/accounts.py:256`). Question 1.
5. **Les notes en attente sur un appareil déconnecté sont perdues** (F14 de s46, `web/lib/review/outbox.ts:32`). s47 rend ce cas plus courant, mais le corriger pose trois questions de plus. Question 2.

## Target story

Je change mon mot de passe dans mon compte, et mes autres appareils sont déconnectés. Source : i001, D-160. Dépend de s46, livrée.

- AC1 : avec l'actuel et un nouveau, le nouveau me connecte, l'ancien non.
- AC2 : deux appareils connectés, je change sur l'un : l'autre est déconnecté, le premier reste connecté.
- AC3 : mot de passe actuel faux : refusé, API comprise, essais limités.
- AC4 : nouveau trop court : refusé avec la limite, l'ancien reste.
- AC5 : session sans compte : refusé, API comprise.
- AC6 : connexion bloquée par trop d'essais ratés : changer depuis un appareil déjà connecté est accepté.

## Premises checked

| Ce que dit la story | Verdict |
|---|---|
| `sign_out_everywhere` ferme toutes les sessions | Vrai (`api/store/account_deletions.py:46`). Un seul appelant (`api/services/account_deletion.py:78`) |
| Ici, la session en cours doit être gardée | **À préciser** : AC2 demande que l'appareil reste connecté, pas que la session soit la même |
| Le service peut reconnaître la session en cours | **Faux aujourd'hui** : une route ne transmet que la personne (`api/auth/access.py:46`). Seul `sign_out` lit le cookie (`api/routes/auth.py:224`) |
| Un compte du faux Google n'a pas de mot de passe | Vrai, essayé. Mais le profil ne le dit pas (fait 2) |
| Un tiers ne peut pas bloquer une personne connectée | Vrai avec un compteur par personne. Quelqu'un qui tient **une de ses sessions** le peut, le temps du blocage |
| Un blocage de la connexion laisse les sessions ouvertes | Vrai, essayé : 429 à la connexion, `/api/me` répond toujours |
| Le code va dans `services/accounts.py` et `store/sessions.py` | Vrai |

## Current state of the code

- **Connexion par mot de passe** (`api/services/accounts.py:148`) : compte l'essai, lit l'empreinte, vérifie hors transaction, puis écrit après avoir relu l'empreinte. Une connexion avec l'ancien mot de passe, en cours pendant le changement, est donc déjà refusée.
- **Compteur** (`api/services/limits.py:45`) : l'essai est gardé dans sa propre transaction, avant la vérification. Un bon mot de passe remet à zéro (`:65`). Les compteurs s'effacent après un jour.
- **Porte** (`api/routes/auth.py:229`) : `not_found` si l'instance n'a pas de mot de passe, puis limite par adresse IP, car chaque empreinte coûte cher.
- **Profil** : `PUT /api/me/profile` (`api/routes/me.py:73`), règle d'accès `Visitor`, puis `require_account` (`api/services/access.py:265`).
- **Écran** : `/me/profile` (`web/app/me/profile/page.tsx`), un formulaire, « Enregistrer », retour à « Moi ».
- **Champ mot de passe** : `web/app/sign-in/password-field.tsx`. Nom `password` et libellé « Mot de passe » **en dur** : deux champs sur un écran demandent de les passer en paramètres. Il sort aussi de `app/sign-in`, pour aller avec les autres dans `web/components/account`.

## Anchor points

| Quoi | Où |
|---|---|
| Route de changement | `api/routes/me.py`, à côté de `change_profile` |
| « Retaper son mot de passe », pour s48, s51 et s53 | `api/services/accounts.py`, ou un module à part : le plan choisit |
| Compteur par personne | `api/services/limits.py`, sur `find_count`, `count_again` et `forget_count` (`api/store/limits.py`) |
| Fermer les sessions | `api/store/sessions.py` ; `sign_out_everywhere` y serait mieux que dans `account_deletions.py` |
| Savoir si le compte a un mot de passe | `Profile` (`api/services/accounts.py:56`) et `ProfileAnswer` |
| Formulaire | `web/app/me/profile` |
| Codes et textes | `web/lib/api/refusal.ts`, `web/messages/fr.json` et `en.json` |
| Contrat | `make contract` après la route |
| Documentation | `docs/architecture.md`, section 7 « Connexion » |

## Verified APIs / functions

- `hash_password(password: str) -> str`, `matches(password: str, stored: str | None) -> bool` : `api/services/passwords.py:23`, `:34`. Lentes, jamais dans `database.write()`. `matches` rend `False` sans empreinte et pour un texte trop long.
- `clean_password(typed, *, min_chars) -> str`, lève `PasswordRefused(code, limit)` : `api/domain/accounts.py`. Codes `password_too_short`, `password_too_long`.
- `count_sign_in(context, identifier, *, now)`, `forget_sign_in(context, session, identifier)`, `count_sign_in_address(context, address, *, now)` : `api/services/limits.py:45`, `:65`, `:36`.
- `open_session(session, person, *, now) -> str` : `api/services/sessions.py:58`. `_fingerprint(token)` y est privée (`:78`).
- `set_cookie(response, token, settings)`, `read_cookie(request)` : `api/auth/session.py`.
- `TooManyRequests(code, *, limit, retry_after)`, `Refused(code, limit=)`, `AccountRequired()` : `api/services/context.py`. Réponses 429, 422 et 401.
- `Password`, texte masqué de 1024 caractères au plus : `api/routes/auth.py:38`.
- `useSend`, `attempt`, `refused`, `fieldOf` : `web/lib/use-send.ts`, `web/lib/api/refusal.ts`.

## Traps & constraints

**API**

- **Deux changements en même temps** : relire l'empreinte dans la transaction qui écrit, comme à la connexion. Sinon le second passe avec un mot de passe déjà remplacé.
- **La vérification est hors transaction, l'action dedans.** La fonction partagée avec s48, s51 et s53 doit donc permettre de confirmer, au moment d'écrire, que l'empreinte n'a pas changé.
- **L'essai se compte avant de vérifier**, et reste compté si la suite échoue. Refuser avant de compter : une session sans compte, un compte sans mot de passe, un nouveau mot de passe trop court.
- **Tout tient dans une transaction** : nouvelle empreinte, sessions fermées, compteur remis à zéro. s48 y ajoutera les codes, s53 les questions : une seule fonction doit poser un nouveau mot de passe.
- **Compte en cours de suppression** : `Visitor` le refuse déjà (`account_being_deleted`, essayé sur le profil). Rien à écrire.
- **s48 changera la réponse** : son AC8 rend de nouveaux codes au même appel. Ne rien anticiper.

**Noms**

- `password` et `password_hash` sont surveillés dans tout le contrat (`api/tests/test_contract.py:18`). Un champ `new_password` échapperait à ce test : ajouter les nouveaux noms à la liste.
- `fieldOf` associe un code à un champ par son début : `password_too_short` ne va qu'à un champ nommé `password`. Un code `password_wrong` irait donc au **nouveau** mot de passe. `current_password_…` va au bon champ.
- Un code sans texte français fait échouer `refusal.test.ts`. L'anglais est à ajouter aussi.

**Site**

- Si la session est renouvelée, une note en attente envoyée au même instant avec l'ancien cookie serait perdue (F14). `SignOut` envoie d'abord les notes en attente (`web/app/me/sign-out.tsx`) : faire de même ici.
- `autoComplete` : `current-password` puis `new-password`, pour que le gestionnaire de mots de passe mette à jour la bonne fiche.
- Les deux formulaires sont séparés : enregistrer son pseudonyme ne doit pas demander de mot de passe.

**Tests**

- Les personnes de test (`join`, `alice`, `sam`) viennent du faux Google et n'ont pas de mot de passe. Partir de `sign_up`, comme `api/tests/services/test_passwords.py:49`.
- `e2e/tests/password.spec.ts` montre l'inscription et la connexion sur deux appareils : bon modèle pour AC2.
- Tests figés de s46 à ne pas modifier : `test_passwords.py`, `test_password_routes.py`, `test_password_mode.py`, `whole_database.py`.

## F14 : ce que l'essai montre

| Qui envoie une note en attente | Réponse | Effet sur l'appareil |
|---|---|---|
| Session inconnue, deck privé ou public | 404 `card_not_found` | Note perdue, annoncée « la carte a changé ou n'est plus là » |
| Compte en cours de suppression | 403 `account_being_deleted` | Note perdue |
| **Une autre personne**, qui peut lire la carte | 200 | Comptée **sur son compte** |

Garder les notes ne suffit donc pas. Trois choix s'ajoutent :

- **À qui sont les notes ?** L'appareil ne l'écrit pas (`web/lib/review/outbox.ts:6`), et l'API ne donne au site aucun identifiant stable de la personne. Gardées telles quelles, elles iraient au compte suivant.
- **Session inconnue et carte disparue ont le même code** : il faut les distinguer.
- **Jusqu'à quand ?** `SignOut` refuse tant qu'une note attend. Gardées pour un compte en suppression, elles l'empêcheraient de se déconnecter (`web/components/account/leaving-screen.tsx:33`). Et une session sans compte effacée les garderait sans fin.

## Open questions

1. **La même session, ou une neuve sur le même appareil ?** Recommandé : **une neuve**. On change de mot de passe parce que quelqu'un l'a peut-être ; il a peut-être aussi la session. Le code est plus court : tout fermer, puis `open_session`. Contrepartie : si la réponse se perd en route, l'appareil est déconnecté et on se reconnecte avec le nouveau.
2. **F14 dans s47, ou à part ?** Recommandé : **à part**, dans une issue et son propre parcours. C'est un défaut déjà présent, aucun critère de s47 n'en parle, et il demande trois décisions. s47 envoie seulement les notes de l'appareil utilisé avant de changer.
3. **Changer lève-t-il le blocage de la connexion ?** AC6 ne le dit pas. Sans cela, les autres appareils, déconnectés, attendent la fin du blocage (15 minutes). Recommandé : **non**, aucune décision ne le prévoit et le message dit déjà d'attendre.
4. **Limites du nouveau compteur** : recommandé, les réglages de la connexion (`SIGN_IN_ATTEMPTS`, `SIGN_IN_WAIT_MINUTES`), sans nouveau réglage, et la limite par adresse IP.
5. **Un nouveau mot de passe identique à l'ancien** : aucune règle. Recommandé : l'accepter, il déconnecte quand même les autres appareils.
6. **Écran** : une section dans « Mon profil », ou une page à part. À trancher au design, avec le message de réussite.

Non vérifié : le comportement d'un vrai gestionnaire de mots de passe, Safari et Firefox.

## Real complexity

**2**, comme dans `docs/stories.md`, sans F14 : une route, un champ de profil, un compteur, un formulaire, aucune migration. **3** avec F14, à cause des trois décisions ci-dessus.

Parcours complet malgré ce score : la story change le contrat d'API.
