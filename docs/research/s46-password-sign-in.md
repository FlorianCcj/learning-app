# Research — Story s46-password-sign-in

Lu le 2026-12-22 sur `feature/s46-password-sign-in`, base `f9b1311`. Les chemins `api/…` courts partent de `api/src/learning_app_api/`.

## The five structuring facts

1. **L'app ne démarre pas en production sans Google, même sans rien régler** : `AUTH_MODE` vaut `google` par défaut (`config.py:39`), et ce mode exige deux valeurs Google (`config.py:153`). AC1 demande donc un nouveau mode **et un nouveau défaut**.
2. **« Compte » veut dire « identité Google » dans le code** : `create_account` et `sign_in` cherchent par `google_id` (`services/accounts.py:64`, `:85`), et `add_account` prend une `Identity` obligatoire (`store/accounts.py:44`). La colonne accepte déjà le vide (`store/tables.py:67`).
3. **Trois fonctions seulement transforment une adresse en accès** : `invitations_to`, `waiting_for` avec `delete_answered`, et `find_by_email`. AC10 se joue là, pas dans chaque service.
4. **Un refus levé dans une transaction efface ce qu'elle a écrit** (`store/engine.py:37`, vérifié). Un essai raté compté puis refusé dans la même transaction ne serait jamais compté : AC8 semblerait codé et ne protégerait rien.
5. **Neuf écrans affichent « Se connecter avec Google »** par un seul composant (`web/components/account/sign-in-link.tsx`), qui part vers `/api/auth/start`. Il n'y a pas que `web/app/sign-in/` à changer.

## Affirmations de la story à corriger

| La story dit | Le code montre | Conséquence |
|---|---|---|
| Compter par identifiant saisi, « sans tenir compte des majuscules » | Le pseudonyme ignore aussi les accents, les espaces autour et le `@` : `Nina`, `@nina`, `NÍNA`, `nína` donnent tous `nina` (`pseudonym_key`, `domain/accounts.py:29`, exécuté) | **Compter sur la forme nettoyée**, sinon chaque variante donne une nouvelle série d'essais |
| Le faux Google « change une adresse sans regarder » | Son identifiant est l'adresse (`routes/auth.py:111`) : il n'en change jamais. C'est le vrai Google qui la remplace (`services/accounts.py:67`) | Deux endroits à protéger : la création, et cette ligne 67 |
| « Vérifiée » est à noter par compte | `google_id` rempli dit déjà que Google, ou son mock, a donné l'adresse | Une colonne n'est peut-être pas utile ici (question 3) |
| Découper en mettant AC8 à AC11 dans la seconde partie | AC9 et AC11 sont presque tenus ; AC10 touche la création de compte | La vraie coupe est AC8 seul (voir « Split proposal ») |

Le reste des notes est exact : fichiers, fonctions, compteur à la minute, absence de contrainte sur l'adresse.

## Target story

S'inscrire avec pseudonyme, adresse et mot de passe, garder ses decks, se reconnecter ailleurs, sans réglage Google. Sources : i001, D-159, D-160 (l'avertissement), D-163. Critères AC1 à AC12 dans `docs/stories.md`.

**Attention :** s46 et D-159 à D-163 ne sont pas encore dans `dev`, donc pas dans cette branche. Ils sont non commités sur `chore/stories-internal-sign-in`. `/ztp-design` et `/ztp-plan` lisent `docs/stories.md` ici et ne trouveraient pas la story. Il faut d'abord fusionner ce découpage, puis mettre cette branche à jour.

Relecture du découpage : `Stories ready: yes`. Son constat majeur q1 (AC8) est corrigé mais pas relu.

| Critère | Aujourd'hui |
|---|---|
| AC1, AC2 | À faire. Le message actuel est « AUTH_MODE must be google in production » (`config.py:164`) |
| AC3 | La reprise des decks existe : `_enter` et `give_everything` (`services/accounts.py:187`, `store/accounts.py:73`) |
| AC4 | L'âge et le pseudonyme sont vérifiés ; adresse et mot de passe à ajouter. L'API renvoie **une** erreur à la fois |
| AC5 | Pseudonyme : fait (`free_pseudonym`). Adresse : rien, deux comptes sur une même adresse sont acceptés (exécuté) |
| AC6, AC7, AC8 | À faire |
| AC9 | Presque tenu : voir « Verified APIs » |
| AC10 | À faire, dans les trois fonctions du fait 3 et dans `create_account` |
| AC11 | Le compte en suppression ne peut déjà qu'annuler (`auth/access.py:46`). Reste à vider l'empreinte |
| AC12 | Texte à écrire |

## Current state of the code

- **Réglages** : `config.py`, `_contradictions` et `_holes_in_production`. `ADMIN_GOOGLE_IDS` reste tel quel : un compte sans `google_id` n'est jamais administrateur (`services/accounts.py:130`, `services/reports.py:80`). s49 s'en occupe.
- **Entrée** : `routes/auth.py`. `/start` choisit selon le mode, `/mock` entre, `/pending` et `/account` finissent une première connexion Google grâce au cookie chiffré `sign_in`. `_arrive` pose le cookie et montre les decks ajoutés.
- **Qui appelle** : `auth/access.py`. Chaque route déclare une règle ; un test refuse les autres.
- **Limites** : `auth/limits.py` compte toute écriture par minute, 300 par session et 3000 par adresse IP. Une connexion y passe déjà.
- **Site** : `sign-in/page.tsx` (texte et lien Google), `sign-in/mock/`, `sign-in/welcome/` (âge, adresse affichée, profil).
- **Ce que le site sait du mode** : `fake_sign_in` seulement (`routes/instance.py:14`). Rien ne dit s'il faut proposer un mot de passe ou Google.

## Anchor points

| Quoi | Où |
|---|---|
| Mode, défaut, refus de démarrer | `config.py:39`, `:153`, `:163` |
| Dire au site quoi proposer | `Instance`, `routes/instance.py` |
| Inscription et connexion | à côté de `sign_in_as` et `create_account`, `routes/auth.py`, avec la règle `Visitor` |
| Cas d'usage | `services/accounts.py`, en gardant `_enter` |
| Règles pures (longueur, identifiant, adresse) | `domain/accounts.py` |
| Compteur d'essais | `services/limits.py`, `store/limits.py` |
| Adresse non vérifiée | `store/access.py:67`, `store/groups.py:113` et `:131`, `store/accounts.py:31` |
| Effacement | `make_tombstone`, `store/account_deletions.py:84` |
| Liens « Se connecter » | `sign-in-link.tsx`, utilisé dans `app/page.tsx`, `catalog`, `join`, `me`, `me/groups`, `sign-in`, `access-screen`, `guest-notices`, `once-notice` |
| Champs et erreurs | `profile-fields.tsx`, `ERROR_CODES` dans `web/lib/api/refusal.ts`, `web/messages/{fr,en}.json` |

## Verified APIs / functions

- `create_account(context, identity, *, visitor, age_declared, pseudonym, first_name, last_name, now) -> SignedIn` ; `sign_in(context, identity, *, visitor, now) -> SignedIn | None`.
- `free_pseudonym(context, session, text, *, holder=None)` : lève `pseudonym_invalid` ou `pseudonym_taken`.
- `clean_email(address)` : espaces et majuscules seulement. `looks_like_email(text)` : 254 caractères au plus.
- **Un pseudonyme ne peut pas contenir de `@` à l'intérieur** (`ALLOWED`, `domain/accounts.py:11`) : pseudonyme et adresse ne se confondent jamais.
- `safe_destination(path)` (`auth/sign_in.py:36`) : à appliquer à la page demandée, qui vient du navigateur.
- `count_request(session, key, *, now) -> int` (`store/limits.py`) : ajoute un ; ne sait ni lire, ni remettre à zéro, ni expirer.
- `_address(request, settings)` (`auth/limits.py:47`) : adresse IP du visiteur ; privée au module.
- `_key(…)` (`services/limits.py:37`) : empreinte qui change **chaque minute et chaque jour**. Reprise telle quelle, elle remettrait les essais à zéro.
- `UseCaseError(code, *, limit=None)` : `limit` peut porter une durée jusqu'au site. `TooManyRequests` ne l'accepte pas et impose le code `too_many_requests` ; D-150 demande un code propre à ce blocage.
- `database.write()` prend le verrou dès le début (`BEGIN IMMEDIATE`) : vérifier puis écrire dans le même bloc suffit à garantir une adresse unique.

**Ce qui protège déjà le mot de passe (AC9)** : une demande mal formée n'est jamais recopiée dans la réponse (`routes/errors.py:47`, exécuté) ; une erreur SQL ne montre pas ses valeurs (`store/engine.py:61`, exécuté) ; l'export liste ses champs un par un (`services/exports.py:68`).

**Empreinte du mot de passe, sans nouveau paquet** (mesuré sur ce Mac, Python 3.14.2, `cryptography` 51.0.1) :

| Fonction | Réglage | Durée | Mémoire |
|---|---|---|---|
| `Argon2id` de `cryptography`, avec `derive_phc_encoded` et `verify_phc_encoded` (depuis la 45.0.0, notre minimum) | 19 Mio, 2 passes, 1 voie | 17 ms | 19 Mio |
| `hashlib.scrypt` | N=2^14, r=8, p=5 | 118 ms | 16 Mio |
| `hashlib.scrypt` | N=2^17, r=8, p=1 | 211 ms | 128 Mio, et échoue sans `maxmem` |

Les trois réglages sont des minimums de l'OWASP (Password Storage Cheat Sheet), qui conseille Argon2id et garde scrypt pour les cas où il manque. Le format « PHC » contient ses réglages : on peut les durcir plus tard. **Recommandé : Argon2id.** Non vérifié : qu'il marche sur Vercel et dans l'image Docker.

## Traps & constraints

**Migration : oui**, `0027`. Au moins une colonne vide par défaut pour l'empreinte. Pas de contrainte unique sur l'adresse : des doublons peuvent exister, et le verrou suffit. Base dédiée à la story.

**Retour en arrière (D-145).** La version précédente croit toute adresse vérifiée : sur une base avec des comptes à mot de passe, elle leur ouvrirait les partages en attente. Elle exige aussi Google pour démarrer en production. Rien n'est en ligne, donc le risque est nul aujourd'hui ; à écrire dans la PR.

**Sécurité**
- Calculer l'empreinte **hors** de `database.write()` : une seule écriture à la fois, tout le monde attendrait.
- Des essais envoyés en même temps passeraient tous avant le comptage. Compter **avant** de vérifier, remettre à zéro après un succès.
- Compte inconnu, ou compte Google sans mot de passe : même calcul, même réponse.
- Une limite par adresse IP touche une école entière : elle doit être bien plus haute que 5.
- Mot de passe : prévoir aussi une longueur maximale, assez grande pour une phrase (au moins 64, OWASP). Sans elle, un texte énorme occupe le serveur.
- Ne pas nettoyer le mot de passe comme les autres champs (espaces, majuscules).

**Tests à changer, car la règle change**
- `api/tests/test_config.py` : `PRODUCTION` est en mode `google`, et la ligne 34 fixe ce défaut.
- `api/tests/test_contract.py:85` : démarre en production avec Google. `ALLOWED` (`:17`) refuse tout nouveau champ `email` non déclaré.
- `tests/stack/test_stack.py:68` : texte exact du refus.
- `e2e/tests/sign-in.spec.ts:5` et `sharing.spec.ts:105` : cherchent « Se connecter avec Google ».
- `test_every_setting_is_documented…` : chaque réglage nouveau va dans `.env.example` et `docker-compose.yml`.

**Tests qui ne bougent pas** : les aides `join`, `account` et `signIn` passent par le mock ou par `create_account(Identity…)`. Garder cette signature évite de toucher des dizaines de fichiers.

**Site**
- `fieldOf` relie une erreur à son champ par le début du code : `email_…`, `password_…`. `email_not_verified` existe déjà, attention à la confusion.
- `once-notice.tsx` et d'autres composants affichent le lien sans connaître le mode. Envoyer tous les liens vers `/sign-in` évite de le leur transmettre.
- Le lien part toujours avec la page à retrouver (`next`) : à garder à travers l'inscription.
- Champs lisibles par un gestionnaire de mots de passe : `username`, `current-password`, `new-password`.

**Documents** : `docs/deployment.md` (étape 3 « Le client Google », tableau des variables, « Ne pas définir `AUTH_MODE` »), `docs/architecture.md` (§ connexion, l. 285 à 289, données gardées l. 314), `docs/prd.md` (l. 65 à 68, CA-42, CA-61, périmètre), `.env.example`, et les textes `aboutEmail`, `whatGoogleGives`, `signIn`.

**Stories voisines** : s47 et s48 reprendront la vérification du mot de passe et les compteurs ; s49 reprend les administrateurs ; s50 retire les adresses des écrans. Ne rien anticiper.

## Open questions

1. **Longueur minimale : tranchée.** 16 caractères, réglable, choisi par la personne le 2026-12-22 (D-159). L'OWASP juge faible moins de 15 sans double authentification.
2. **Nom du mode et défaut.** Recommandé : `password`, par défaut. En mode `mock`, proposer aussi le mot de passe, comme la story le suggère.
3. **Adresse vérifiée : colonne ou `google_id` ?** Recommandé : `google_id` rempli, sans colonne. Mais relier un compte à Google plus tard devra alors vérifier que les deux adresses sont les mêmes.
4. **Où compter les essais ?** `request_counts` a presque ce qu'il faut (clé illisible, nombre, début), mais la clé doit tenir 15 minutes et passer minuit. À trancher au plan : cette table ou une autre.
5. **Pendant un blocage, dire combien de temps attendre ?** Utile, et sans danger si la réponse est la même pour un compte inconnu.
6. **Inscription : un écran ou deux ?** À trancher au design.
7. **Limite par adresse IP pour les connexions** : aucune valeur dans la story ni dans les décisions.

## Real complexity

**4, comme annoncé, mais dans le haut.** Le code existant aide : reprise des decks, sessions, compte en suppression, erreurs qui ne recopient rien. Ce qui pèse : un défaut de sécurité à changer, une migration, trois accès à fermer, deux écrans à dessiner, neuf liens. J'estime 12 tâches, contre une dizaine conseillée, et une vingtaine de tests sur 25.

## Split proposal

Facultatif. Recommandé : **garder une seule story**, et regrouper au plan. Si le plan déborde, la coupe est :

- **s46** — s'inscrire et se connecter : AC1 à AC7, AC9 à AC12.
- **nouvelle story (s54)** — limiter les essais : AC8 et la limite par adresse IP. Elle se livre seule, sans écran nouveau. À fusionner **avant** toute mise en ligne.
