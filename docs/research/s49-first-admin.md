# Research — Story s49-first-admin

Lu le 2026-12-23 sur `feature/s49-first-admin`, puis relu sur `0e4f1e7`, avec s46, s47 et s48 : les numéros de ligne sont ceux de cette version. `api/…` abrège `api/src/learning_app_api/…`. Tout est établi par lecture : rien n'a été lancé.

## The five structuring facts

1. **L'empreinte des codes utilisés ne doit pas dépendre de `SESSION_SECRET`.** Les compteurs d'essais utilisent `Context.key_for`, tirée de ce secret (`api/services/context.py:30`). Avec elle, changer `SESSION_SECRET`, ce que conseille l'étape 8 du guide, ferait oublier tous les codes : AC2 serait faux. En développement sans secret, un redémarrage suffirait (`:27`).
2. **La règle de `SECRET_MIN_CHARS` ne se reprend pas telle quelle.** `_is_weak` juge faible un secret absent (`api/config.py:226`) : l'app refuserait de démarrer sans code, contre AC4. Elle ne doit s'appliquer que si un code est donné.
3. **Une table liée au compte par `CASCADE` tient AC8 sans code de plus.** `erase_personal_rows` suit les clés étrangères (`api/store/account_deletions.py:53`). Une colonne sur `users` devrait, elle, être ajoutée à la main à `make_tombstone` (`:81`).
4. **Le code n'est utilisable qu'une fois par stack de test.** Un test de bout en bout qui le saisit avec un compte neuf prend le rôle au compte partagé de `signInAsAdmin` et casse `moderation.spec.ts`.
5. **La personne qui met en ligne doit connaître le code.** Les commandes du guide créent un secret sans l'afficher (`docs/deployment.md`, étape 4), et Vercel ne le remontre plus. Copier ce modèle donnerait un code que personne ne connaît.

## Target story

Je mets un code d'installation dans la configuration, je m'inscris, je le saisis, et la modération s'ouvre. Source : i001, D-161. Critères AC1 à AC10 dans `docs/stories.md`. Dépend de s46 et s25, livrées. Relecture du découpage : `Stories ready: yes`.

| Critère | Aujourd'hui |
|---|---|
| AC1, AC9 | À faire : route, page, deux tables |
| AC2 | À faire. L'écriture prend le verrou dès le début (`Database.write`, `api/store/engine.py`) : vérifier et écrire dans la même transaction suffit |
| AC3 | À faire. Le compteur de s47 convient |
| AC4 | À faire dans `_holes_in_production` (`api/config.py:185`) |
| AC5 | `require_account` refuse déjà une session sans compte (`api/services/access.py:265`). À appeler **avant** de compter et de comparer |
| AC6 | Tenu dès que le rôle porte l'identifiant interne du compte |
| AC7 | Tenu dès que `is_admin` lit la base. Une variable inconnue est ignorée (`extra="ignore"`, `api/config.py:32`) |
| AC8 | Tenu par la table (fait 3) |
| AC10 | À faire : un champ dans l'aperçu, un texte à l'écran |

## Premises checked

| Ce que dit la story | Verdict |
|---|---|
| `is_admin` et `read_profile` lisent la configuration | Vrai (`api/services/reports.py:79`, `api/services/accounts.py:300`). La règle y est écrite **deux fois** : à réunir |
| Le code suit la règle de `SECRET_MIN_CHARS` | **À moitié** : voir le fait 2 |
| La base garde l'empreinte de tous les codes | Possible, mais pas avec la clé des compteurs (fait 1), ni dans `request_counts`, effacée après un jour (`KEEP`, `api/services/limits.py:15`) |
| « Le premier saisira le code » (tests) | Vrai seulement si tous partagent le même compte, et si « déjà administrateur » a sa réponse (« Settled here ») |
| « Deux administrateurs nommés » est à retirer du guide | **Vrai après s52 seulement.** D'ici là, un administrateur seul ne voit pas les signalements de ses decks (`_not_on_my_deck`, `_not_mine`) |
| Nommer ne demande plus de redéployer (D-161, « Consequences ») | Vrai pour s51. **Faux pour AC9** : une variable n'est lue qu'au déploiement suivant |
| Liste des fichiers qui citent `ADMIN_GOOGLE_IDS` | Incomplète. À ajouter : `docs/architecture.md:469`, `docs/prd.md:68`, `.env.example:5`, `docker-compose.yml:99`, les commentaires en tête de `services/reports.py` et `routes/me.py` |

## Current state of the code

- **Droit d'administrer** : `is_admin(context, user)` compare `google_id` à la configuration. Appelée par `comment`, `read_removal` et `_admin`, toutes avec une session ouverte. Un compte à mot de passe n'est donc jamais administrateur.
- **Effet immédiat** : le droit est relu à chaque requête. Le donner ou le retirer compte tout de suite, sans toucher aux sessions.
- **Démarrage** : la construction sur Vercel lance `store.migrate`, qui lit tous les réglages (`api/store/migrate.py:97`). Un code trop court arrête donc la mise en ligne, avec le nom de la variable et jamais sa valeur (`hide_input_in_errors`).
- **Suppression** : `preview` (`api/services/account_deletion.py:42`) ne dit rien du rôle. Le compte est désactivé dès la demande : la modération s'arrête ce jour-là, pas 30 jours après.
- **Site** : `/me` montre « Modération » si `profile.admin` ; `/moderation` est introuvable pour les autres. Rien d'autre à changer pour AC1 et AC7.
- **Journaux** : l'app n'écrit aucun journal à elle. Une demande mal formée n'est pas recopiée dans la réponse.

## Anchor points

| Quoi | Où |
|---|---|
| Réglage | `INSTALL_CODE`, `SecretStr` facultatif, `api/config.py`. `admin_google_ids` et `admins` disparaissent |
| Rôle et codes utilisés | Nouveaux `store/administrators.py` et `services/administrators.py`, avec leur test. s51 s'y ajoutera |
| Droit | `is_admin(session, user)`, lu par `reports.py` et `read_profile` |
| Compteur d'essais | `services/limits.py`, sur `_count_attempt` (`:88`) et `_attempts_key` (`:115`) |
| Route | Règle d'accès `Visitor` : elle refuse déjà un compte en cours de suppression |
| Aperçu de suppression | `DeletionPreview`, `DeletionPreviewAnswer`, `web/app/me/delete` |
| Erreurs | `web/lib/api/refusal.ts`, `web/messages/{fr,en}.json` |
| Contrat | `make contract` ; nouveau champ secret à surveiller dans `api/tests/test_contract.py` |

## Migration

**Oui, `0029` : deux tables, rien de modifié ailleurs.** `0028` est prise par s48.

| Table | Colonnes | Pourquoi |
|---|---|---|
| `administrators` | `user_id` (clé, `CASCADE`) | Le rôle part avec le compte. s51 compte les restants dans la même transaction. Pas de date de nomination : un nouvel administrateur voit aussi les anciens signalements |
| `used_install_codes` | `fingerprint` (clé), `used_at` | **Aucun lien vers la personne** : la ligne survit au compte. La date aide à repérer un vol |

- **Retour à la version précédente** (D-145) : elle ignore les deux tables. Personne n'administre pendant ce temps. Un compte qu'elle efface garde sa ligne dans `administrators` : ne compter que les comptes vivants.
- **Défaire la migration, ou restaurer une sauvegarde**, fait oublier les codes utilisés : l'ancien resservirait s'il est encore dans la configuration. À écrire dans le guide : mettre un nouveau code, ou aucun.

## Settled here

- **Empreinte** : SHA-256 simple, comme les sessions (`api/services/sessions.py:78`). Le code est long et tiré au hasard : une fonction lente n'apporte rien.
- **Même forme partout** : enlever les espaces et retours à la ligne autour, des deux côtés, avant de comparer **et** de calculer l'empreinte. Sinon la même valeur, écrite autrement, ressert.
- **Comparaison** : sur les empreintes, avec `hmac.compare_digest`. Encoder comme `api/services/passwords.py:50` : un demi-caractère envoyé par un programme ne doit pas faire planter.
- **Taille** : un maximum sur la route, et **le même** sur le réglage. Sinon l'app démarre avec un code qu'on ne peut pas saisir.
- **Production** : refuser aussi un code qui commence par `local-only`, ou égal à `SESSION_SECRET` ou `CRON_SECRET` (même raison que #56).
- **Ordre** : compte exigé, déjà administrateur, essai compté dans sa propre transaction, puis une transaction qui relit compte, suppression en cours et code utilisé, et écrit les deux lignes.
- **Déjà administrateur** : réponse à part (`already_admin`), sans regarder le code ni le consommer. Elle ne dit rien du code. Elle sert si la réponse s'est perdue et que la personne renvoie le formulaire.
- **Une réponse pour faux, déjà utilisé et absent** : même statut, même code d'erreur (`install_code_wrong`). Ni `/api/instance` ni la page ne disent si un code attend.
- **Limite** : `SIGN_IN_ATTEMPTS` et `SIGN_IN_WAIT_MINUTES`, comptés à part, par personne. Pas de nouveau réglage. Bloqué, le bon code est refusé aussi.
- **Pas de mot de passe à retaper** : D-161 ne le demande que pour nommer quelqu'un.
- **Dernier administrateur** : personne d'autre avec un compte vivant et sans suppression en cours (note de s51). L'API n'exige pas de confirmation à part. Deux administrateurs qui partent au même instant ne sont pas avertis : AC9 est le recours.
- **Longueur minimale en dur** (32), comme les autres secrets : l'abaisser n'aiderait personne.
- **Développement** : `docker-compose.yml` donne un code public `local-only…`, refusé en production. Vide : personne.

## Traps & constraints

**Sécurité**

- Le code ne va jamais dans une adresse de page, donc pas de lien `?code=`. Formulaire en `method="post"`, comme `sign-in-form.tsx`, et `SecretStr` dans le modèle.
- Montrer quel compte va recevoir le rôle : sur un navigateur partagé, on peut être connecté avec celui d'un autre. Le compte peut aussi changer dans un autre onglet : l'API doit refuser si ce n'est plus celui affiché (proposé au design).
- **Code volé et déjà utilisé** : la personne reçoit la même réponse que pour un code faux. Le guide doit donner la commande qui liste les administrateurs et celle qui retire un rôle, comme il lit déjà la base avec `turso db shell`. Avant s51, c'est le seul moyen.

**Tests**

- `make_settings` ignore un réglage inconnu : `admin_google_ids` laissé dans un test ne lève aucune erreur. À retirer partout : `conftest.py:62`, `test_config.py:21` et `:53` à `:55`, `test_contract.py:114`, `test_reports.py:147`, `:168`, `:187`, `:208`, `:244`.
- Les cinq tests de `test_reports.py` veulent deux ou trois administrateurs. Prévoir une aide qui donne le rôle directement. s52 et s51 la reprendront.
- `signInAsAdmin` : se connecter, saisir le code si le rôle manque, accepter « déjà administrateur ». Deux tests en parallèle partagent les cinq essais du compte.
- AC2, deux personnes à la fois : deux fils et une barrière, comme `test_sign_in_rules.py`. À relancer avec `make test-turso`.
- AC9 se teste dans les services, avec deux réglages sur la même base. Pas de bout en bout.
- « Même après un redémarrage » : rouvrir un `Context` avec un **autre** `session_secret`, sinon le fait 1 passe inaperçu.

**Documents** : `docs/deployment.md` (étape 4, étape 6, étape 8, dépannage, « Open points »), `docs/architecture.md` (sections 7 et 9, et une ligne « Rôle d'administrateur » au tableau RGPD), `docs/prd.md:68`, `.env.example`.

## Meeting points with other stories

| Story | Où ça se touche | Conséquence |
|---|---|---|
| s47, s48 | **Fusionnées, cette branche les contient.** `limits.py`, `accounts.py`, `test_contract.py`, l'étape 8 du guide | s49 reprend `_count_attempt(context, key, blocked, now=)` et `_attempts_key(context, kind, who)`, avec un nouveau genre. Les codes de secours dépendent de `SESSION_SECRET`, pas ceux de s49 : le guide distingue les deux |
| s50 | Textes, contrat généré, `prd.md` | Conflits simples : relancer `make contract` |
| s52 | `services/reports.py`, `test_reports.py`, `moderation.spec.ts` | Après s49 |
| Toutes | Prochaine décision : 166 (`docs/decisions/README.md`) | s49 la prend, écrite avec le plan |

**Ce que s52 attend de s49** : `is_admin` lue en base ; plusieurs administrateurs faciles à créer dans les tests ; `signInAsAdmin` qui marche. s49 garde `_not_on_my_deck`, `_not_mine` et `seen_by` tels quels : s52 les retire.

## Screens for the design phase

| Écran | Nouveau ou dérivé | Champs | États |
|---|---|---|---|
| Devenir administrateur | Dérivé de « Se connecter » et de « Changer mon mot de passe » (s47) : `Screen`, un champ, un bouton. Page neuve, composants existants | Code d'installation, en texte visible (raison dans le design) | Sans compte : lien « Se connecter » qui revient ici. Avec compte : « @pseudonyme deviendra administrateur ». Déjà administrateur : pas de formulaire, lien vers la modération. Refusé. Bloqué, avec la durée. Réussi : la modération s'ouvre, avec le conseil de retirer le code |
| Supprimer mon compte | Existant | Aucun | Dernier administrateur : `Message` `warning` sur la page, et la même phrase dans la confirmation |

La page est la même pour tous, code configuré ou non. Le compte en cours de suppression ne la voit pas : `layout.tsx:106` montre déjà l'annulation. Aucun composant ne manque.

## Open questions

Rien ne bloque le plan. Non vérifié, faute de compte Vercel :

- la saisie d'un secret à la main dans `vercel env add` ;
- « Redeploy » prend-il la nouvelle valeur d'une variable (déjà noté dans le guide) ;
- l'effet d'« Instant Rollback », qui remet les anciennes variables : un ancien code **déjà utilisé** reste refusé, un ancien code **jamais utilisé** marcherait.

L'export « Mes données » ne dira pas que l'on est administrateur : aucune décision ne le prévoit.

## Real complexity

**3, comme annoncé.** Une migration de deux tables, une route, une page dérivée, un champ d'aperçu. Le poids est dans les tests à rebrancher et le guide. Estimation : 9 tâches et une quinzaine de tests sur 25. Pas de découpage. Parcours complet : droits, migration et contrat.

## Questions for the person

**Répondu le 2026-12-23.** Les options ci-dessous restent pour mémoire.

- Q1 : Page à part, sans lien dans l'app ; son adresse est dans le guide.
- Q2 : Les essais ratés bloquent le compte qui se trompe.
- Q3 : Pas de notification : s51 montrera la liste.
- Q4 : L'avertissement tel qu'il est écrit dans le design.
- Q5 : Mise en ligne après s52.

1. **Où est la page ?**
   - A. À part, sans lien dans l'app, adresse dans le guide. **Recommandé** : une seule personne s'en sert, une fois.
   - B. Un lien dans « Moi ». Tout le monde le verrait.
   - Changer plus tard : facile.
2. **Qui les essais ratés bloquent-ils ?**
   - A. Le compte qui se trompe. **Recommandé.** Risque accepté : on peut essayer avec plusieurs comptes. C'est sans effet sur un code tiré au hasard, mais l'app ne peut pas savoir si le tien l'est.
   - B. Toute l'instance. N'importe quel compte pourrait alors t'empêcher de saisir le tien.
   - Changer plus tard : facile.
3. **Un code sert alors qu'il y a déjà un administrateur : le prévenir ?**
   - A. Non. **Recommandé** : s51 montrera la liste, et d'ici là le guide donne la commande.
   - B. Une notification. Plus sûr si le code est volé, mais c'est une règle de plus que D-161 ne prévoit pas.
   - Changer plus tard : facile, sans migration.
4. **Que dit l'avertissement au dernier administrateur ?** Proposé : « Vous êtes le dernier administrateur. Dès que vous supprimez votre compte, plus personne ne traite les signalements. Pour nommer un autre administrateur, il faudra mettre un nouveau code d'installation dans la configuration. »
   - Changer plus tard : facile.
5. **Mettre en ligne dès s49, ou attendre s52 ?**
   - A. Attendre s52. **Recommandé** : avant elle, un administrateur seul ne voit pas les signalements de ses propres decks. s51 peut attendre.
   - B. Dès s49, avec cette limite écrite dans le guide.
   - Changer plus tard : sans coût.

**Ce que tu feras à la mise en ligne**

1. Créer un code au hasard et le ranger dans ton gestionnaire de mots de passe. Vercel ne le remontrera pas.
2. L'enregistrer **avant** le premier déploiement, à l'étape 4 : pas besoin de redéployer.
3. T'inscrire, ouvrir la page, saisir le code.
4. Retirer la variable. Un code utilisé ne ressert pas, sauf si la base est restaurée ou recréée.
