# Research — Story s50-no-email-sharing

Code lu sur `dev` à `ebfd2ca`, puis **revu sur `6057f61`**, qui contient s47, s48 et s49. s52 (`8062703`) n'est pas encore fusionnée. `api/…` abrège `api/src/learning_app_api/…`.
Ni s47, ni s48, ni s49 ne changent le partage ou les invitations : seules des lignes ont bougé.

## The five structuring facts

1. **Aucune migration, aucun réglage, aucun paquet.** Tout se déduit de `AUTH_MODE` (`api/config.py:44`). Le contrat gagne un champ dans `Instance` (`api/routes/instance.py:9`) et un code d'erreur.
2. **Une adresse n'entre que par deux portes** : `share` (`api/services/sharing.py:120`), pour un deck, une carte ou un dossier, et `_read` (`api/services/groups.py:346`), pour l'aperçu, la création d'un groupe et l'invitation.
3. **Le refus des listes se fait dans `read_invitees`, pas après** (`api/domain/groups/invitees.py:39`). Sinon, une adresse écrite deux fois resterait « doublon » au lieu de « non reconnue » : AC2 serait faux.
4. **Les tests de l'API et du navigateur tournent sur le faux Google** (`api/tests/conftest.py:61`, `.env.example:13`). Aucun test existant ne doit changer. En retour, **aucun test du navigateur ne peut voir AC1, AC2 et AC4** sans une stack en `AUTH_MODE=password`.
5. **Sans Google, un partage par adresse est aujourd'hui accepté et ne s'ouvre jamais** pour un compte à mot de passe : `invitations_to` exige `google_id` (`api/store/access.py:67`). s46 a fermé l'accès, s50 ferme la saisie.

## Premises checked

| Ce que dit la story | Verdict |
|---|---|
| Code : `share`, `_read`, `_invite`, `invitees.py` | Vrai. `_invite` n'a rien à changer : il ne traite que les lignes valides (`api/services/groups.py:316`) |
| Texte `shared` à changer | **Faux.** Il ne s'affiche que si ce qui a été tapé contient `@` et a été accepté (`web/components/access/share-form.tsx:113`). Sans Google, il disparaît seul. De même pour le badge « adresse » de l'aperçu |
| Textes `to`, `inviteesHint`, `person_unknown` à changer | Vrai. Les deux premiers ont besoin de **deux versions** (AC4 et AC5). `person_unknown` est choisi par code d'erreur, sans connaître le mode |
| Le site doit savoir si l'instance vérifie les adresses | Vrai. `google_sign_in` ne suffit pas : il est faux avec le faux Google. `password_sign_in` non plus : il est vrai avec lui |
| Dans le PRD, noter CA-40 et CA-43 | **Incomplet.** Trois règles promettent aussi l'adresse : `docs/prd.md:148`, `:149` et `:195` |
| Le code des invitations par adresse reste | Vrai et sans effort : rien à retirer dans `store/` ni dans les trois lectures protégées par s46 |

Découpage : `Stories ready: yes`, avec un constat majeur qui porte sur s46, pas sur s50.

## Target story

Partager ou inviter par pseudonyme seulement, tant que l'instance ne vérifie pas les adresses. Source : i001, D-163.

| Critère | Aujourd'hui |
|---|---|
| AC1 refus d'une adresse, rien de gardé, conseil | À faire |
| AC2 liste : adresses non reconnues, seuls les pseudonymes invités | À faire |
| AC3 même réponse avec ou sans compte | Vrai entre deux adresses d'autres personnes. **Ma propre adresse répond autrement** (`share_with_self`, `api/services/sharing.py:122`) : sans Google, le nouveau refus passe avant |
| AC4 écrans sans adresse | À faire |
| AC5 faux Google inchangé | Déjà tenu et déjà testé : à ne pas casser |

## Where an address can be typed or is mentioned

| Endroit | Aujourd'hui | Sans Google |
|---|---|---|
| Accès d'un deck, d'une carte, d'un dossier (`web/app/{decks,cards,labels}/[id]/access`) | Un seul composant, `AccessPanel` puis `ShareForm`. Libellé `Access.to` | Libellé sans e-mail, refus de l'API |
| Créer un groupe (`web/app/groups/new`), inviter (`web/app/groups/[id]`) | Un seul composant, `InviteesForm`. Aide `Groups.inviteesHint` | Aide sans adresse, lignes non reconnues |
| Partager avec un groupe | Choix dans une liste | Rien à faire |
| Transmettre la Création (`transfer-panel.tsx`) | Pseudonyme seulement, texte et API (`api/services/transfers.py:63`) | Rien à faire |
| Suppression de compte, liens et codes, signalements | Aucune adresse | Rien à faire |
| Notifications | « aucun e-mail », vrai dans tous les cas | Rien à faire |
| Connexion, inscription, « Moi » | L'adresse sert à se connecter | Rien à faire |
| Invitations déjà là : `onlyYou`, `cancelWarning`, l'adresse elle-même | Affichées si une invitation existe | Voir plus bas |
| Documentation de l'API | `NewAccess` et `NewGroup` parlent d'adresse (`api/routes/sharing.py:62`, `api/routes/groups.py:28`) | Préciser « si l'instance les vérifie » |

Les textes sont aux mêmes lignes dans `web/messages/fr.json` et `en.json` : 376 (`person_unknown`), 493 (`to`), 497 (`shared`), 529 et 536 (invitation), 821 (`inviteesHint`), 825 (badge). Les écrans ajoutés par s47 à s49 ne parlent d'adresse que pour se connecter (code de secours) : rien à y faire.

## Invitations already in a database

Cas : une base servie avec le faux Google, ou en mode mot de passe depuis s46, puis l'instance n'accepte plus les adresses. Rien n'est en ligne : seules des bases locales sont concernées.

- **Elles n'ouvrent rien** à un compte à mot de passe. Un compte venu de Google ou de son faux garde les siennes tant que sa session vit : son adresse a été vérifiée, D-163 est respectée.
- **Elles restent visibles** : adresse pour leur auteur, « Invitation en attente » pour les autres (D-64). On peut les annuler.
- **Elles s'effacent seules** : 30 jours pour un partage, 60 pour un groupe (`INVITATION_DAYS`, puis autant « sans suite », `api/services/groups.py:302`). Le passage quotidien ne dépend pas du mode.
- **Un dossier partagé seulement avec une adresse reste un dossier** jusque-là, puis redevient une étiquette (`api/services/sharing.py:253`).

**Réglé : on n'y touche pas.** Les effacer demanderait une migration ou un geste au démarrage, pour des données qui partent seules, et qui serviraient si Google revenait avant.

## Anchor points

| Quoi | Où |
|---|---|
| « Cette instance vérifie les adresses » | Propriété de `Settings`, à côté de `password_sign_in` (`password_sign_in`, `api/config.py`) : vraie pour `google` et `mock`, fausse pour `password` et `off` |
| Le dire au site | `Instance`, `api/routes/instance.py` |
| Refuser un partage | `share`, après les droits, avant `check_content` et avant toute lecture par adresse (`api/services/sharing.py:118`) |
| Refuser dans une liste | Paramètre de `read_invitees`, passé par `_read` |
| Écran de partage | `AccessPanel` lit déjà `getInstance()` (`access-panel.tsx:29`) : une propriété de plus à `ShareForm` |
| Écrans de groupe | `groups/[id]/page.tsx:43` lit déjà l'instance pour les responsables ; `groups/new/page.tsx` doit la lire |
| Nouveau code d'erreur | `ERROR_CODES` (`web/lib/api/refusal.ts:4`) et les deux fichiers de textes |
| Contrat | `make contract` |

## Verified APIs / functions

- `share(context, person, kind, target_id, to, right, *, now) -> None` ; `Refused(code)` donne un 422.
- `read_invitees(text: str, known: set[str], *, max_lines: int) -> Invitees` ; `Line` : `address`, `pseudonym`, `duplicate`, `unknown`.
- `looks_like_email(text) -> bool` (`api/domain/accounts.py:39`). `nina@example`, sans point, n'est pas une adresse : il donne déjà `person_unknown`.
- Un pseudonyme ne contient jamais de `@` à l'intérieur (`api/domain/accounts.py:12`) : refuser les adresses ne bloque aucun pseudonyme.
- `getInstance()` (`web/app/decks/data.ts:122`), côté serveur, sans cache.
- `sign_up(context, *, visitor, age_declared, pseudonym, email, password, now)` : crée un compte sans Google, pour les tests.

## Traps & constraints

- **Ne pas lier la règle à « pas de mot de passe »** : Google viendra à côté du mot de passe. La propriété doit dire « les adresses sont vérifiées ».
- **Pas de nouveau réglage, exprès** : l'activer sans Google contredirait D-163. `AUTH_MODE` est déjà ce réglage.
- **Refus avant lecture** : ne pas appeler `find_by_email` pour décider. La réponse et le travail restent les mêmes avec ou sans compte (D-62).
- **Garder l'ordre des refus** : sans compte, 401 ; sans droit, 403 ; puis l'adresse.
- **Nouveau code plutôt que `person_unknown`** : AC1 demande un conseil, et D-150 un code qui dit d'où vient l'erreur. Ne pas le commencer par `pseudonym_` ni `name_` : `fieldOf` le rattacherait à un champ (`web/lib/api/refusal.ts`, `fieldOf`).
- **`person_unknown`** : retirer « ou donnez une adresse e-mail complète » dans tous les modes. Avec Google, le libellé du champ le dit encore. `sharing.spec.ts:18` ne cherche que « Aucune personne ».
- **`messages.test.ts`** impose les mêmes clés dans les deux langues ; `refusal.test.ts`, un texte par code.
- **Anglais** : « Username » dans le compte et le partage, « Pseudonym » dans les groupes et la transmission. Les nouveaux textes prennent « Username », comme le profil.

**Tests qui partagent par adresse : ils restent, sur le faux Google, et prouvent AC5**

| Fichier | Où |
|---|---|
| `api/tests/services/test_sharing.py` | l. 144 à 209 |
| `api/tests/services/test_groups.py` | l. 51 à 77, 103, 135 à 168 |
| `api/tests/services/` : `test_shared_cards.py:111`, `test_folders.py:195` et `:249`, `test_notifications.py:126`, `test_sign_in_rules.py:141` et `:159`, `test_passwords.py` (AC10 de s46, figé) | |
| `api/tests/routes/` : `test_sharing.py:34` et `:49`, `test_groups.py:3` à `:48` | |
| `api/tests/domain/test_invitees.py` | Tout le fichier. Il appelle `read_invitees` sans dire si les adresses comptent : un paramètre obligatoire obligerait à le modifier |
| `e2e/tests/sharing.spec.ts:56` (CA-40), `groups.spec.ts:17` (CA-43) | |
| `e2e/tests` : dix usages du libellé « Pseudonyme ou e-mail » (`app.ts`, `sharing`, `folders`, `account-deletion`) | Ce libellé ne doit pas changer avec le faux Google |

- **AC3 et AC5 seraient verts avant le code.** Pour être rouge, le test d'AC3 vérifie aussi le refus, et compare trois adresses : avec compte, sans compte, la mienne. AC5 n'a pas besoin d'un nouveau test.
- **AC1 et AC2 côté API** : contexte en `auth_mode="password"`. Le mock y est fermé, donc comptes par `sign_up` ou l'aide `account` des services.

**Documents à changer** : `docs/prd.md` (148, 149, 195, CA-40, CA-43 : « avec Google seulement »), `docs/architecture.md` (« Adresse e-mail », risque « Savoir si une adresse a un compte », tableau RGPD), `docs/deployment.md`, `docs/stories.md`. `docs/storyboards.html` montre des adresses : il décrit la cible avec Google, on le laisse.

**Collisions** : s47, s48 et s49 sont fusionnées. Il reste s52, prête : elle touche `docs/prd.md`, `docs/architecture.md`, `docs/deployment.md`, `docs/stories.md` et `web/messages/*.json`, à d'autres endroits que s50. Dans `docs/`, chercher le texte et non la ligne. Elle ne change ni le contrat, ni `refusal.ts`.

## What the screens need

Aucun écran nouveau, aucun composant nouveau : deux formulaires dérivés.

| Écran | Champ | États |
|---|---|---|
| Accès (deck, carte, dossier) | Pseudonyme, avec les suggestions actuelles ; droit | Normal ; adresse refusée avec le conseil et le code ; pseudonyme inconnu ; partagé ; ancienne invitation en attente |
| Créer un groupe, inviter | Liste de pseudonymes | Normal ; aperçu avec des lignes ignorées ; aperçu sans personne à inviter ; envoyé |

- Le créateur voit deux champs proches sur la page d'accès : « Pseudonyme » et, plus bas, « Pseudonyme de la personne » (transmission). Les libellés doivent se distinguer.
- Avec Google ou son faux, les deux écrans restent comme aujourd'hui.

## Open questions

Pour le plan :

1. **Comment prouver AC4 ?** Recommandé : un `UI check` sur une stack en `AUTH_MODE=password`, dans les deux langues, comme AC12 de s46, et un petit test des textes choisis sans Google. Écarté : un test du navigateur qui se saute tout seul avec le faux Google, car il serait toujours vert ; une deuxième stack dans la CI, coûteuse pour deux libellés.
2. **Vérifié depuis** avec `docker compose config` : `AUTH_MODE=password` donné dans le shell l'emporte sur `.env.example`. Aucune stack n'a été démarrée.

Défaut voisin, hors story, à mettre dans une issue : proposer la Création à un pseudonyme inconnu renvoie `person_not_found` (`api/services/transfers.py:65`), que le site ne connaît pas. Il affiche l'erreur inattendue au lieu de « Aucune personne n'a ce pseudonyme ».

## Questions for the person

**Répondu le 2026-12-23.** Les options ci-dessous restent pour mémoire.

- Q1 : Une phrase dans l'aperçu.
- Q2 : L'aperçu s'ouvre d'abord, un second appui envoie.
- Q3 : Le refus ne nomme pas l'e-mail.

1. **Que dit l'aperçu quand des lignes sont ignorées ?** Un enseignant qui colle 28 adresses verra 28 fois « non reconnu, ignoré », sans raison.
   - A. Rien de plus que ce badge.
   - B. **Recommandé** : une phrase sous l'aperçu, par exemple « On invite par pseudonyme exact. Pour les autres personnes, créez un lien ou un code depuis la page du groupe. »
   - Changer plus tard : un texte par langue.
2. **Que se passe-t-il si on crée le groupe sans regarder l'aperçu ?** Aujourd'hui, le groupe est créé, les lignes ignorées disparaissent sans un mot, et la page dit « Personne n'a encore accepté. » C'est déjà vrai pour un pseudonyme mal écrit ; sans adresses, ce sera courant.
   - A. Laisser ainsi, et ouvrir une issue.
   - B. **Recommandé** : s'il y a des lignes ignorées et que l'aperçu n'a pas été vu, « Créer » ou « Inviter » le montre d'abord ; un second appui envoie. Aucun changement de contrat : le formulaire demande l'aperçu avant d'envoyer. Un doublon ne compte pas comme ignoré. Cela vaut aussi avec le faux Google. D-163 veut justement éviter qu'on croie avoir partagé.
   - Changer plus tard : le formulaire seul.
3. **Le refus d'une adresse nomme-t-il l'adresse e-mail ?**
   - A. « Ici, on ne partage pas avec une adresse e-mail. Donnez le pseudonyme de la personne. »
   - B. **Recommandé** : « Ce n'est pas un pseudonyme. Demandez le sien à la personne et écrivez-le exactement. » Le texte dit quoi faire, et AC4 est tenu même après une erreur.
   - Changer plus tard : un texte par langue.

Aucune ne bloque le design.

## Real complexity

**2, comme annoncé.** Deux refus dans l'API, un champ et un code au contrat, deux formulaires qui choisissent un texte. Neuf tests sur 25 dans le plan, dont un du navigateur pour la question 2, choix B : toujours 2.

Parcours complet malgré ce score : le contrat d'API change.
