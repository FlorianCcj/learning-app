# Research — Story s48-recovery-codes

Lu le 2026-12-23 sur `feature/s48-recovery-codes`, puis vérifié de nouveau le même jour sur `ab6305b` (`dev`, s46 et s47 comprises) : les numéros de ligne viennent de là. Les chemins `api/…` partent de `api/src/learning_app_api/`.

s47 est fusionnée : tout s'appuie sur ses fonctions.

## The five structuring facts

1. **Une migration, `0028`.** Rien dans la base ne peut garder un texte à relire (`api/store/tables.py`).
2. **Un code utilisé remplace toute la série, donc la série est un seul objet** : une ligne chiffrée par compte, réécrite en entier. Pas de ligne par code, pas d'état « utilisé ».
3. **AC8 tient sans toucher au test gelé de s47** : le changement garde sa réponse 204 vide et remplace les codes ; le site les demande juste après, par la route de AC4, avec le nouveau mot de passe qu'il a encore. Voir « AC8 et le test gelé ».
4. **Le générateur de codes existant est trop court** : `new_code` donne 8 caractères, soit 40 bits (`api/domain/groups/codes.py:7`). Assez pour entrer dans un groupe, pas pour ouvrir un compte. À 16 caractères : 79 bits.
5. **Un refus levé dans une transaction efface ce qu'elle a écrit** (`api/store/engine.py:37`). Si « codes illisibles » (AC10) est un refus levé après `confirmed_account`, la remise à zéro des essais est perdue : au sixième bon mot de passe, la personne est bloquée, et ne peut plus demander de nouveaux codes.

## Affirmations de la story à corriger

| La story dit | Le code montre | Conséquence |
|---|---|---|
| La limite peut se compter par adresse IP | Vrai, mais le compteur existant est **commun avec la connexion** (`_password_door`, `api/routes/auth.py:258`) | Des connexions ratées depuis la même adresse, une école par exemple, fermeraient les codes une minute. D-160 dit le contraire : **un compteur à part** |
| Les codes ne vont jamais dans ce que le navigateur garde hors ligne | Il n'y a pas de *service worker* (`docs/architecture.md:114`). `localStorage` ne garde que les notes, l'apparence et un avis déjà lu | Rien à exclure. Le vrai risque est le bouton « Précédent » : voir « Sécurité » |
| Les codes changent avec le mot de passe | Un seul endroit pose un nouveau mot de passe : `_set_password` (`api/services/accounts.py:314`). **L'inscription n'y passe pas** (`:149`) | Une fonction « donner des codes », appelée aux deux endroits et pour AC6 |
| Mes codes se revoient dans le compte | Un compte du faux Google n'a pas de mot de passe | Il n'a pas de codes : `account_without_password`, déjà là |
| — | Le texte `forgottenPassword` de l'inscription dit qu'un mot de passe oublié fait perdre le compte (`web/messages/fr.json:428`) | Il devient faux : à changer dans les deux langues. Aucun test ne le cite |

Le reste est exact : clé tirée de `SESSION_SECRET` par `Context.key_for`, étape 8 du guide sans avertissement (`docs/deployment.md:317`).

## Target story

À l'inscription, l'app donne des codes de secours. Mot de passe oublié : un code permet d'en choisir un autre. Source : i001, D-160. Critères AC1 à AC10 dans `docs/stories.md:1224`. Relecture du découpage : `Stories ready: yes`.

| Critère | Aujourd'hui |
|---|---|
| AC1 | À faire. L'inscription part aussitôt vers la page demandée (`web/app/sign-in/new/sign-up-form.tsx:47`) |
| AC2, AC3, AC9 | À faire. La porte, la recherche du compte et la fermeture des sessions existent |
| AC4, AC6, AC10 | À faire, sur `confirm_password` et `confirmed_account` de s47 |
| AC5 | Presque tenu : l'export liste ses champs un par un (`api/services/exports.py:60`), une demande mal formée n'est jamais répétée (`api/routes/errors.py:50`), une erreur SQL cache ses valeurs |
| AC7 | Tenu sans code avec une table à part : `erase_personal_rows` suit les clés `CASCADE` (`api/store/account_deletions.py:58`) |
| AC8 | À faire dans `_set_password` |

## AC8 et le test gelé

`test_ac2_…` (`api/tests/routes/test_change_password_routes.py:23`) exige un 204 au contenu vide.

| Façon | Ce qu'elle coûte |
|---|---|
| **A. Un second appel, à la route de AC4. Retenue** | Un calcul d'empreinte de plus (17 ms) et un état d'écran : changé, mais codes pas encore reçus. Une réponse perdue se rattrape : les codes se relisent avec le mot de passe. Aucun contrat changé, aucun test touché |
| B. Un champ de la demande qui réclame les codes | Deux réponses de réussite, 204 et 200. Le site n'utilise que la seconde : la première ne sert plus qu'au test |
| C. Changer la réponse, donc le test gelé | Le plus direct : une réponse, sans état de plus. Mais un test gelé ne se modifie pas pendant le code : il faut l'accord de la personne. Touche aussi `test_password_door.py:139`, qui n'est pas gelé |
| D. Une nouvelle route, l'ancienne reste | Une route sans usage, à garder et à surveiller |
| E. Les codes dans un en-tête ou un cookie | Écarté : un en-tête se retrouve dans des journaux, un cookie repart à chaque demande |

Avec A, le remplacement reste **dans la transaction du changement** : même si le second appel échoue, les anciens codes ne marchent plus. Pour l'inscription et AC2, les codes vont dans la réponse elle-même : aucun test gelé ne l'interdit.

## Anchor points

| Quoi | Où |
|---|---|
| Table et migration | `api/store/tables.py`, `migrations/versions/0028_…` ; un module `store` pour lire et remplacer |
| Tirer, lire et montrer un code | `domain/groups/codes.py`, à généraliser avec la longueur ; la règle ne dépend plus des groupes |
| Chiffrer et déchiffrer | Un module de `services`, sur le modèle de `_cipher` (`api/auth/sign_in.py:65`). Pas dans `auth` : `services` ne peut pas l'importer |
| Donner, relire, renouveler, utiliser | `api/services/accounts.py` ou un module à part : le plan choisit |
| Remplacer à chaque changement | `_set_password` (`:314`), qui doit recevoir `context`, pour la clé |
| Routes | `api/routes/auth.py`, à côté de `change_password` (`:188`), règle `Visitor`, avec la porte |
| Compteur à part | `count_sign_in_address` (`api/services/limits.py:40`) : même fonction, autre nom de clé et autre limite |
| Inscription | `sign-up-form.tsx:47` : montrer les codes avant de partir |
| « Mot de passe oublié » | `web/app/sign-in/page.tsx`, sous le formulaire, en gardant `?next=` |
| Compte | Section « Mot de passe » (`web/app/me/profile/page.tsx:27`) et `password-form.tsx` (s47) |
| Codes d'erreur, textes, contrat | `web/lib/api/refusal.ts`, `web/messages/{fr,en}.json`, `make contract` |
| Documents | `docs/deployment.md` étape 8 ; `docs/architecture.md` § 3 (tables), § 7, § 9, données gardées ; `.env.example`, `docker-compose.yml` |

## Verified APIs / functions

- `Context.key_for(purpose) -> bytes` (`api/services/context.py:30`) : 32 octets, une clé par usage. Avec `Fernet(urlsafe_b64encode(…))`, déjà utilisé.
- Essayé : 8 codes de 16 caractères chiffrés font 312 caractères ; déchiffrer prend environ 1 µs ; une autre clé lève `InvalidToken` ; chiffrer deux fois le même texte donne deux résultats différents.
- `confirm_password(context, person, typed, *, now) -> str` (`:192`) : compte l'essai, **le bon mot de passe aussi**. `confirmed_account(context, session, person, fingerprint) -> User` (`:208`) : seul à remettre le compteur à zéro, dans une transaction d'écriture.
- `_set_password(session, account, fingerprint)` : pose l'empreinte et ferme toutes les sessions. `_enter(session, account, visitor, now) -> SignedIn` (`:305`) : reprend les decks créés sans compte et ouvre une session neuve.
- `find_by_sign_in_key(session, key)` (`api/store/accounts.py:61`) : seulement les comptes à mot de passe. `sign_in_key(typed)` nettoie l'identifiant.
- `read_code(text)` : enlève espaces et tirets, ignore la casse, rend `None` si ce n'est pas un code.
- `_arrive(…)` (`api/routes/auth.py:276`) : cookie et page suivante. `safe_destination` : à appliquer à `destination`.
- `navigator.clipboard.writeText`, avec le texte « Copié » : modèle dans `web/components/groups/group-links.tsx`.

## Tranché par le code ou par une décision

| Sujet | Choix | Pourquoi |
|---|---|---|
| Où garder | Une table, une ligne par compte, clé `user_id` en `CASCADE` | Effacée sans code de plus (AC7). Hors de `User`, que l'app lit à chaque demande |
| Longueur | 16 caractères, montrés par groupes de 4, en dur | Protège à elle seule d'un essai au hasard. Un réglage ne servirait qu'à l'affaiblir |
| Nombre | `RECOVERY_CODES`, réglable | Question 1 |
| Limite | `RECOVERY_RATE_LIMIT_ADDRESS`, par minute et par adresse IP, compteur à part. Proposé : 60 | Un essai coûte un calcul d'empreinte. Pas de compteur par compte : un tiers bloquerait la personne (story, D-160) |
| Réponse à un mauvais code | Un seul code d'erreur pour : compte inconnu, sans mot de passe, sans codes, codes illisibles, code faux ou déjà remplacé | AC3. Dire « illisible » ici révélerait que le compte existe |
| Usage | `_set_password`, nouveaux codes, puis `_enter` | D-160 ; D-159 pour les decks créés sans compte |
| Blocage de la connexion | Un code le traverse, mais ne le lève pas | AC9 ; même choix qu'à s47 |
| Essais de « retaper son mot de passe » | Remis à zéro quand un code sert | Toutes les sessions sont fermées : qui bloquait n'est plus là |
| Compte en cours de suppression | Un code connecte, et on ne peut qu'annuler. Il n'annule rien lui-même | Comme le mot de passe (s46, AC11 ; D-80) |
| Savoir si un compte a des codes | Pas de champ dans le profil : la réponse vient après le mot de passe | Rien à ajouter à `Profile`, que deux tests gelés de s46 comparent en entier |
| Texte copié | Les codes seuls, un par ligne | Un papier perdu ne dit pas à qui est le compte |

## Sécurité

- **Deux essais au même instant.** Calculer l'empreinte du nouveau mot de passe d'abord, hors transaction. Puis une seule transaction : trouver le compte, déchiffrer, comparer, remplacer, ouvrir la session. Le verrou est pris au début (`BEGIN IMMEDIATE`) : le second essai lit la nouvelle série. À tester avec deux envois.
- **Durée de la réponse.** Dans cet ordre, l'empreinte est calculée pour tout le monde, compte connu ou non.
- **Comparer** avec `hmac.compare_digest`, après `read_code` : sur un texte accentué, elle lève une erreur (essayé), donc un 500 qui répondrait autrement. Comparer avec tous les codes, sans s'arrêter au premier.
- **Nouveau mot de passe trop court** : refusé avant de regarder le compte. Le code n'est pas perdu.
- **Lire et renouveler** : `POST` ou `PUT`, jamais `GET` ni l'adresse de la page. Relire les codes **dans** la transaction de `confirmed_account`, sinon un changement en cours donnerait les anciens.
- **Session volée sans mot de passe** : ne voit aucun code. Elle peut seulement bloquer 15 minutes (risque accepté, s47).
- **Clé par compte** : ajouter l'identifiant du compte au nom de la clé. Une ligne recopiée sur un autre compte devient illisible, sans code de plus.
- **Contrat** : nommer les champs `recovery_code` et `recovery_codes`, et les ajouter à `SECRET_FIELDS` (`api/tests/test_contract.py`). `code` tout court ne peut pas être surveillé : les groupes s'en servent. À l'entrée, `SecretStr` avec une taille maximale.
- **Journaux** : un code ne va ni dans l'adresse, ni dans une erreur, ni dans l'affichage d'un objet Python (`repr=False`).
- **Cache** : aucune réponse de l'API ne dit `Cache-Control`. Ajouter `no-store` à celles qui portent des codes.
- **Bouton « Précédent »** : le navigateur peut remontrer une page quittée, codes compris. Quitter l'écran avec `location.replace`, et vider les codes de l'état. À vérifier dans un vrai navigateur.
- **Changement de `SESSION_SECRET`** : tous les codes deviennent illisibles, et une personne qui a oublié son mot de passe n'a plus de moyen de revenir. À écrire à l'étape 8 du guide. Voir la question 3.

## Traps & constraints

- **Retour en arrière (D-145).** La version précédente ignore la table : un mot de passe changé avec elle laisserait les anciens codes valables. Rien n'est en ligne, donc sans effet aujourd'hui ; à écrire dans la PR.
- **`make dev-api` n'a pas de `SESSION_SECRET`** (`Makefile:29`) : la clé change à chaque démarrage, donc les codes deviennent illisibles. Pratique pour voir AC10 ; à dire, pour ne pas croire à un défaut. Docker a une valeur fixe.
- **Codes illisibles ou absents : un état dans la réponse, pas un refus** (fait 5). Relire cinq fois ses codes, puis une sixième, doit marcher : un test.
- **Tests à ne pas modifier** : les quatre de s46 et les deux de s47. `SignedIn` et la réponse d'inscription peuvent gagner un champ : aucun ne les compare en entier.
- **Tests du navigateur à changer, non gelés** : `e2e/tests/password.spec.ts:19` et `change-password.spec.ts` attendent `/decks` juste après l'inscription. L'écran des codes s'intercale.
- **`Makefile:20`** : la nouvelle limite doit aussi être relevée pour les tests du navigateur.
- **Chaque réglage** va dans `.env.example` et `docker-compose.yml` (`api/tests/test_config.py:98`).
- **`fieldOf`** relie une erreur à un champ par son début : l'erreur commune ne doit commencer par aucun nom de champ, et `password_too_short` va au champ `password`.
- **s47, notes en attente** : le second appel de AC8 part après `ratings.hold`, pas dedans, pour ne pas les retenir plus longtemps.
- **s53** ajoutera les questions dans `_set_password`, et une seconde voie sur l'écran « Mot de passe oublié ». Ne rien anticiper.

## Écrans, pour le design

Tous demandent le mot de passe dans l'instance (`password_sign_in`). Aucune maquette n'existe.

| Écran | Nouveau ou dérivé | Champs et actions | États |
|---|---|---|---|
| **Mes codes de secours**, bloc commun aux quatre cas | **Nouveau** | Liste des codes, « Copier », suite | Copié ; copie refusée par le navigateur (les codes restent sélectionnables) |
| Après l'inscription, à la place du formulaire | Reprend le bloc | « Continuer » vers la page demandée | Page rechargée : les codes ne sont plus là, ils se revoient dans le compte |
| **Mot de passe oublié** | **Nouveau**, proche de « Se connecter » | Identifiant (`username`), code, nouveau mot de passe (`new-password`) | Refus commun, en haut ; mot de passe trop court ou trop long, sous le champ ; trop de demandes ; réussite : le bloc des codes |
| Se connecter | Dérivé | Un lien « Mot de passe oublié ? » | — |
| Codes dans le compte, `/me/profile/…` | Dérivé de « Changer mon mot de passe » | Mot de passe actuel ; « Voir mes codes », « En demander de nouveaux » (à confirmer : les anciens ne marcheront plus) | Mot de passe faux ; bloqué, avec la durée ; aucun code ; illisibles, avec la proposition d'en demander ; bloc des codes |
| Mon profil | Dérivé | Un lien de plus dans la section « Mot de passe » | Absent sans mot de passe |
| Changer mon mot de passe | Dérivé | Le bloc des codes après la réussite | Changé, mais codes pas reçus : le dire, et mener à la page des codes |

À dire à l'écran : un code sert une fois et remplace toute la série ; plusieurs codes servent à les ranger à plusieurs endroits. Système de design : pas de message de réussite (déjà noté à s47), et pas de composant « liste à copier ».

## Questions for the person

**Répondu le 2026-12-23.** Les options ci-dessous restent pour mémoire.

- Q1 : 8 codes, réglable.
- Q2 : Pas de confirmation : un bouton « Continuer ».
- Q3 : La personne l'apprend quand elle ouvre ses codes, plus un avertissement à l'étape 8 du guide de déploiement.
- Q4 : Les deux phrases, telles quelles.

1. **Combien de codes ?** (a) 8, comme le propose la story ; (b) moins, 4 par exemple, plus faciles à ranger, puisqu'un seul sert. **Recommandé : 8**, réglable par `RECOVERY_CODES`. Changer plus tard : une valeur, qui ne vaut que pour les séries suivantes.
2. **Après l'inscription, faut-il confirmer qu'on a rangé ses codes ?** (a) Un simple bouton « Continuer » ; (b) une case « J'ai rangé mes codes », obligatoire. **Recommandé : (a)** : une case se coche sans lire, et les codes se revoient dans le compte. Changer plus tard : un écran et ses tests.
3. **Si le secret de l'app change, qui prévient ?** D-160 et AC10 : l'app le dit quand on veut revoir ses codes. Une personne qui ne regarde pas l'apprend le jour où elle a oublié son mot de passe : son compte est alors perdu. (a) L'accepter, avec un avertissement dans le guide de mise en ligne ; (b) prévenir aussi chaque personne connectée, par un bandeau. **Recommandé : (a)** : ce changement est rare et volontaire. Changer plus tard : un champ du profil, un bandeau, pas de migration.
4. **Ces deux phrases engagent l'app. Conviennent-elles ?** « Sans votre mot de passe ni un de ces codes, votre compte et vos decks sont perdus : personne ne peut vous les rendre. » et « Un seul code suffit pour entrer dans votre compte, tout de suite : gardez-les comme un mot de passe. » **Recommandé : oui.** s53 changera la première (AC11). Changer plus tard : deux textes, dans deux langues.

Rappel, déjà accepté par D-160 : qui trouve un code et connaît le pseudonyme prend le compte sans délai, et le titulaire n'est pas prévenu.

## Open questions

- Le retour arrière du navigateur après `location.replace`, et la copie dans Safari sur iPhone : non vérifiés.
- Un vrai gestionnaire de mots de passe sur « Mot de passe oublié » : non vérifié.
- Le verrou à deux envois simultanés sur Turso, avec deux processus : à couvrir par `make test-turso`. Ici, lu dans le code seulement.
- 60 essais par minute et par adresse : proposé, aucune mesure derrière.

## Real complexity

**4, comme annoncé.** s46 et s47 ont déjà la porte, les sessions, la preuve du mot de passe et l'effacement. Reste : une table, trois routes (utiliser, relire, renouveler), une réponse d'inscription, deux écrans nouveaux, quatre dérivés, deux réglages. J'estime 10 tâches et une vingtaine de tests sur 25. Parcours complet : migration, écrans, contrat.

## Split proposal

Facultatif. Recommandé : **garder une seule story**. Si le plan dépasse 10 tâches ou 25 tests :

- **s48** — recevoir, revoir et renouveler ses codes : AC1, AC4 à AC8, AC10.
- **story suivante** — se servir d'un code : AC2, AC3, AC9.

Les deux ensemble en ligne : la première promet ce que seule la seconde tient.
