# Avancement · Learning App

Statuts : `fait` · `partiel` · `à faire` · `sans objet`. Le tableau se met à jour sur place.

| N° | Phase | Statut | Date | Preuve |
|----|-------|--------|------|--------|
| 1 | Intention | fait | 2026-12-20 | `docs/INTENT.md` : 5 sections, 106 critères numérotés, dont 2 « plus tard » |
| 2 | Outils, dépôt, CLAUDE.md | fait | 2026-12-20 | `make check`, `make test-stack`, `make security`, CI (`.github/workflows/ci.yml`), `README.md`, `CLAUDE.md` qui renvoie à l'intention |
| 3 | CDC / TAD / CDR | fait | 2026-12-20 | TAD 0.8 (`docs/specs/tad.md`). CDC et CDR sans objet (D-124) |
| 4 | Architecture, design system, règles | fait | 2026-12-20 | Thèmes (D-48, `web/app/themes.css`) et storyboards. API et site : couches en place, un test par couche. Composants dans les six thèmes. Une règle par couche dans `.claude/rules/`, chacune avec ses vérifications essayées |
| 5 | Découpage en lots | fait | 2026-12-20 | `lots.md` : 29 lots en 4 versions, chacun des 104 critères de la première version dans un lot et un seul. Issues GitHub pour la V1 (lots 1 à 10) |
| 6 | Lots | fait | 2026-12-21 | 29 lots sur 29 livrés, PR 20 fusionnée dans `dev` (73c96db) |
| 7 | Revue et sécurité | fait | 2026-12-21 | Revue de la PR 20 et contrôle de sécurité : 10 constats, 10 corrigés (#21 à #30, `lots.md`). Revue UX des storyboards (`docs/revues-ux/`) |
| 8 | Production | partiel | 2026-12-21 | `vercel.json` ajouté ; comptes, variables et mise en ligne à faire (`docs/deploiement.md`) |

## Changelog

Entrée la plus récente en premier. Une entrée passée ne se réécrit pas.

### 2026-12-21 · Phase 7 · Revue, sécurité, corrections

- Revue de la PR 20 : 5 constats (#21 à #25), dont un grave (lien de lecture sur une étiquette). Contrôle de sécurité : 5 constats (#26 à #30), dont un grave (analyse non bornée d'un fichier importé). Tous corrigés, un commit par issue.
- Décisions : D-148 (exporter demande un compte), D-149 (remplace D-82, mots neutres), D-150 (chaque erreur montre son code), D-151 (un administrateur ne traite pas les signalements de ses propres decks).
- PR 20 fusionnée dans `dev` (73c96db). Contrôles : API 791, Turso 791, e2e 170, stack 32, CI verte.

### 2026-12-20 · Lot 29 · Supprimer son compte

- « Supprimer mon compte » sur « Moi » : une seule confirmation, qui liste ce qui sera proposé (avec la première personne à choisir) et ce qui sera effacé.
- Se reconnecter pendant le délai n'ouvre que « Suppression en cours » : annuler ou se déconnecter.
- Tests : `tests/services/test_account_deletion.py`, `tests/routes/test_account_deletion.py`, `e2e/tests/account-deletion.spec.ts`.

### 2026-12-20 · Lot 28 · Transmettre un deck

- Dans le partage d'un deck, d'une carte ou d'une étiquette, le créateur seul voit « Transmettre le rôle de créateur » : proposer, suivre l'échéance, voir la personne préconisée, annuler.
- « Rôles de créateur proposés » sur « Moi », ouvert aussi par la notification, même sans accès à l'objet : ce que le rôle engage, la date limite, accepter ou refuser.
- Le rôle de créateur n'est pas un accès : il n'a pas d'identifiant à retirer, et un propriétaire ne peut ni le transmettre ni le prendre.
- Tests : `tests/domain/test_succession.py`, `tests/services/test_transfers.py`, `tests/routes/test_transfers.py`, `e2e/tests/transfer.spec.ts`.

### 2026-12-20 · Lot 27 · Exporter ses données ou un deck

- « Télécharger mes données » sur « Moi » : compte, decks créés, cartes, étiquettes, groupes (noms seuls), progression, notes et signalements ; aucune donnée personnelle d'un autre.
- « Exporter pour Anki » sur la page d'un deck : cartes basiques, inversées et à trous avec leur complément, mes étiquettes en tags, sans progression.
- Test e2e du lot 22 corrigé : il attendait la disparition d'un texte qui n'était pas affiché, et donc pas la révocation.
- Tests : `tests/domain/test_anki_export.py`, `tests/routes/test_exports.py`, `e2e/tests/export.spec.ts`.

### 2026-12-20 · Lot 26 · Importer un deck Anki

- Importer un `.apkg` depuis le même écran que les autres fichiers, avec ou sans compte : un nouveau deck par sous-deck, cartes basiques, inversées et à trous avec leur complément ; le rapport liste les images et sons retirés, Image Occlusion et les types personnalisés.
- Les trois versions du format donnent le même résultat ; un `.colpkg`, une version inconnue ou un fichier trop gros une fois décompressé sont refusés avec une explication.
- Tests : `tests/domain/test_anki.py`, `tests/services/test_anki_import.py`, `tests/routes/test_imports.py`, `e2e/tests/anki.spec.ts` (paquet `e2e/fixtures/langues.apkg`).

### 2026-12-20 · Lot 25 · Signaler et modérer un deck public

- Signaler un deck public d'un autre (motif et texte) ; « Mes signalements » montre le texte, l'état, la décision et les échanges, et accepte un commentaire même après la décision.
- Modération (administrateurs seulement, refusée par l'API aux autres) : prendre en charge, garder, retirer du catalogue avec un motif, répondre, autoriser une republication.
- Retrait : le deck redevient privé tout de suite, ceux qui l'avaient ajouté sont prévenus ; le créateur reçoit le motif, conteste une fois, et ne republie qu'avec l'accord d'un administrateur.
- Tests : `tests/services/test_reports.py`, `tests/routes/test_reports.py`, `e2e/tests/moderation.spec.ts`.

### 2026-12-20 · Lot 24 · Publier un deck et le trouver au catalogue

- Publier depuis la page d'un deck (gestion) : avertissement sur le pseudonyme, étiquettes publiques en saisie libre avec propositions et nombre de decks, langue facultative proposée d'après l'interface.
- Catalogue dans la navigation : recherche par nom, étiquettes publiques combinées, langue ; un deck public se lit, s'ajoute aux révisions et se copie ; sans compte, refusé, API comprise.
- Repasser en privé : dans N jours (ceux qui l'ont ajouté le gardent) ou tout de suite ; ils sont prévenus, les copies restent.
- Étiquettes publiques préparées par un import : vues seulement de qui gère le deck tant qu'il n'est pas public, puis proposées à la publication.
- Tests : `tests/services/test_catalog.py`, `tests/routes/test_catalog.py`, `e2e/tests/catalog.spec.ts`.

### 2026-12-20 · Lot 23 · Suivre la progression de la classe

- « J'enseigne à ce groupe », jamais coché d'avance ; les membres reçoivent une notification toujours affichée ; un modérateur ne voit jamais le suivi, API comprise.
- L'élève est prévenu avant d'entrer (invitation, code, lien) de qui verra sa progression ; il arrête ou reprend le partage depuis la page du groupe et voit sa propre ligne.
- Suivi : filtres combinés (nom montré ou pseudonyme, deck, ajouté, part acquise), ensemble calculé sur les élèves montrés, « ne partage pas » hors de l'ensemble ; évolution semaine par semaine depuis l'entrée.
- Tests : `tests/domain/test_history.py`, `tests/services/test_class_tracking.py`, `tests/routes/test_class_tracking.py`, `e2e/tests/class-tracking.spec.ts`.

### 2026-12-20 · Lot 22 · Entrer dans un groupe par un lien ou un code

- Page du groupe : créer un lien et son code (limites, validation), le copier, le révoquer, changer la validation ; demandes à faire entrer une à une ou toutes ensemble ; une demande refusée rend sa place.
- « Entrer dans un groupe » (`/join`, `/join/<code>`) : le code, puis sur la même page le nom du groupe et le choix de montrer son nom, rien de coché d'avance ; un code faux, périmé ou révoqué ne dit rien du groupe.
- Correction : la case d'âge cochée avant le chargement complet de la page n'était plus décochée par React (cause d'un test e2e intermittent).
- Tests : `tests/domain/test_codes.py`, `tests/services/test_group_links.py`, `tests/routes/test_group_links.py`, `e2e/tests/group-links.spec.ts`.

### 2026-12-20 · Lot 21 · Partager avec un groupe

- Partager un deck, une carte ou un dossier avec un groupe dont on est responsable ; chaque membre qui a accepté le reçoit, ceux qui entrent plus tard aussi.
- Retirer un membre, ou le voir partir, lui retire ce que le groupe donnait ; une invitation non acceptée ne donne rien.
- Écran « Accès » : « Groupe élève-2nde » dans la liste, retrait possible.
- Tests : `tests/services/test_group_sharing.py`, `tests/routes/test_groups.py`, `e2e/tests/group-sharing.spec.ts`.

### 2026-12-20 · Lot 20 · Créer un groupe et y inviter

- Créer un groupe avec un nom et une liste collée ; aperçu ligne par ligne (adresse, pseudonyme, doublon, non reconnu), sans dire si une adresse a un compte ; aucun lien créé.
- « Moi > Groupes » montre les invitations à accepter, même notification coupée ; accepter demande de choisir si l'on montre son nom, rien n'est coché d'avance.
- Responsables : « en attente », puis « sans suite » pour un refus comme pour une expiration ; l'adresse n'est montrée qu'à qui l'a saisie.
- Un modérateur invite et retire des membres ; un membre ne peut ni inviter ni voir les autres membres, API comprise.
- Tests : `tests/domain/test_invitees.py`, `tests/services/test_groups.py`, `tests/routes/test_groups.py`, `e2e/tests/groups.spec.ts`.

### 2026-12-20 · Lot 19 · Donner un lien de lecture

- Lien de lecture sur un deck ou un dossier, par qui le gère : nombre de navigateurs et durée proposés par l'instance, modifiables ; le lien n'est montré qu'une fois.
- Sans compte, le lien ouvre une session : lecture et révision, ni modification ni copie ; revenir avec le même navigateur ne compte pas deux fois.
- Révoqué ou périmé : plus d'accès ; usage sans compte désactivé : le lien ne s'ouvre pas et ne se crée pas.
- À la connexion, le compte garde sa progression sur les cartes qu'il connaissait (CA-102).
- Test corrigé : `labels.spec.ts` attend la fermeture de la fenêtre d'étiquettes (échec intermittent, le test vérifiait un mot présent dans la fenêtre).
- Tests : `tests/services/test_reading_links.py`, `tests/routes/test_reading_links.py`, `e2e/tests/reading-links.spec.ts`.

### 2026-12-20 · Lot 18 · Gérer et suivre un dossier

- Suivre un dossier : ses decks, et ceux qu'on y range ensuite, entrent dans mes révisions ; je suis prévenu et peux retirer un deck.
- Gérer un dossier ne donne au plus que l'édition de son contenu (CA-34) ; accès d'une carte par chemin : direct, deck, dossier (CA-20).
- Tests : `tests/services/test_folders.py` et `e2e/tests/folders.spec.ts`, avec le lot 17.

### 2026-12-20 · Lot 17 · Partager un dossier

- Partager une étiquette en fait un dossier : refus si elle porte un objet que l'on ne gère pas, confirmation avec le nombre d'éléments ouverts.
- « Ranger dans un dossier » : seulement les dossiers où l'on a l'édition, avec le nombre de personnes qui auront accès ; « rangé par @x ».
- Cesser de partager ou supprimer le dossier : les autres perdent l'accès et sont prévenus ; ce que d'autres y avaient rangé en sort.
- Un nom d'étiquette égal à celui d'un dossier est refusé ; à l'import, il est ignoré et le rapport le dit (CA-106).
- Tests : `tests/services/test_folders.py`, `tests/routes/test_folders.py`, `e2e/tests/folders.spec.ts`. Lots 17 et 18 écrits ensemble : un seul commit.

### 2026-12-20 · Lot 16 · Supprimer un deck et le récupérer

- Supprimer un deck en différé (lecture et copie jusqu'à la date, annulation possible) ou tout de suite.
- Corbeille : mes decks en attente d'effacement, et mes cartes d'un deck que quelqu'un d'autre a supprimé.
- Proposer d'exporter ou de transmettre avant de supprimer : à brancher aux lots 27 et 28.

### 2026-12-20 · Lot 15 · Être prévenu de ce qui change

- Cloche, historique par jour avec filtres, et choix des notifications ; trois types restent activés et disent pourquoi.
- Partage reçu, accès perdu, carte remise à zéro ou suspendue pour tous : chacun est prévenu, une fois par geste.
- Signaler une erreur dans une carte, depuis le deck ou pendant une révision ; ceux qui peuvent la modifier la corrigent ou la classent, et l'auteur le sait.

### 2026-12-20 · Lot 14 · Partager une carte, copier un deck

- Partage d'une carte seule, rangée dans « Cartes partagées avec moi », à réviser comme un deck.
- Copie d'un deck ou d'une carte : à soi, sans progression ni étiquettes, avec la mention de son origine.

### 2026-12-20 · Lot 13 · Corriger des cartes que d'autres révisent

- Recherche et filtres dans un deck ; correction, déplacement, étiquetage, suspension et suppression de plusieurs cartes à la fois.
- Une suppression s'annule pendant 10 secondes (réglable) ; deux personnes ne s'écrasent pas l'une l'autre.

### 2026-12-20 · Lot 12 · Déléguer des droits sur un deck

- Gestion et propriété déléguées sans dépasser son droit ; chacun peut quitter un deck partagé ; le créateur ne se retire pas.
- Suspension et réactivation d'une carte pour tous, avec le pseudonyme de qui l'a fait.

### 2026-12-20 · Lot 11 · Partager un deck avec une personne

- Partage d'un deck par pseudonyme ou adresse exacte, en lecture, édition, gestion ou propriété ; liste des accès avec leur origine.
- Un deck partagé n'entre dans les révisions que si on l'ajoute ; la progression reste si l'accès est retiré puis rendu.
- Choix fait : une invitation non ouverte expire aussi pour une personne qui a un compte, sinon la liste dirait qui en a un.

### 2026-12-20 · Lot 10 · Se connecter avec Google

- Connexion Google (code et PKCE) et faux Google, compte créé seulement après l'âge et le pseudonyme, tout ce qui a été fait sans compte passe sur le compte.
- Sessions sans compte limitées et effacées, notes anciennes effacées, trop d'écritures refusées pour une minute.
- Essayé avec un faux serveur Google, pas avec un vrai compte.

### 2026-12-20 · Lot 9 · Régler l'app

- Fait : écran « Moi > Réglages » (style montré sur une carte, mode, langue, version) ; les sélecteurs quittent l'en-tête et la version quitte le pied de page.
- Commit / PR : `feat(settings): choose the look and the language [#17]`.

### 2026-12-20 · Lot 8 · Réviser sur téléphone, même sans réseau

- Fait : la session continue quand le réseau coupe, l'app dit combien de notes attendent, et chacune compte une seule fois ; annuler marche aussi sans réseau.
- Fait : manifeste et icônes pour installer l'app. Reste à essayer sur un vrai iPhone et un vrai Android.
- Test remplacé : « la carte reste là et la note peut être redonnée » ne correspondait plus à CA-71.
- Commit / PR : `feat(review): keep reviewing without network [#16]`.

### 2026-12-20 · Lot 7 · Préparer un examen

- Fait : créer un examen (date, decks, étiquettes), charge par jour annoncée avant la création, révision du jour de l'examen, retour au rythme normal après la date.
- Une simulation jour par jour vérifie que chaque carte passe avant la date, quel que soit le délai.
- Commit / PR : `feat(exams): prepare an exam [#15]`.

### 2026-12-20 · Lot 6 · Trier et réviser par étiquette

- Fait : poser mes étiquettes sur un deck ou une carte, réviser un thème (une carte atteinte deux fois ne compte qu'une fois), renommer et supprimer une étiquette.
- Fait : les étiquettes du fichier importé sont proposées dans l'aperçu, modifiables, puis posées.
- Commit / PR : `feat(labels): sort and review with personal tags [#14]`.

### 2026-12-20 · Lot 5 · Écrire des cartes à trous et dans les deux sens

- Fait : cartes à trous et dans les deux sens, une progression par partie ; barre d'outils et aperçu ; modifier une carte (correction mineure ou changement de sens) ; supprimer une carte ou un deck.
- Constat corrigé : une carte remplie de trous inachevés bloquait l'API pendant une minute ; la lecture se fait maintenant en une passe, avec un test.
- S'appuie sur D-147, encore « Proposée ».
- Commit / PR : `feat(cards): write cloze and two-way cards [#13]`.

### 2026-12-20 · Lot 3 · Importer un fichier CSV ou Markdown

- Fait : import CSV, TSV et Markdown avec aperçu, dans un nouveau deck ou un deck existant ; doublons laissés de côté ; rapport à télécharger ; encodages d'Excel convertis.
- Codé selon D-146, encore « Proposée ».
- Les étiquettes du fichier sont signalées, pas reprises : lot 6.
- Nouveaux réglages : `IMPORT_MAX_MB`, `IMPORT_MAX_CARDS`, `IMPORT_DRAFT_HOURS`.
- Commit / PR : `feat(imports): import CSV and Markdown files [#11]`.

### 2026-12-20 · Lot 4 · Choisir sa session de révision

- Fait : écran « Réviser » et barre de navigation ; révision du jour avec choix de la taille, apprendre, bachoter ; cartes nouvelles, fragiles et acquises par deck ; suspendre, réactiver et remettre à zéro une carte, pour soi.
- Changement par rapport au lot 2 : les cartes nouvelles n'entrent plus d'office dans la révision d'un deck, l'app propose de les apprendre (D-93). Les tests du lot 2 ont été adaptés.
- Nouveaux réglages : `FRAGILE_BELOW`, `NEW_CARDS_PER_SESSION`.
- Commit / PR : `feat(review): choose what to review [#12]`.

### 2026-12-20 · Lot 2 · Réviser ses cartes

- Fait : on révise un deck carte par carte, on note, on annule sa dernière note, tout au clavier si on veut. FSRS décide du jour de retour ; une carte « à revoir » revient aussi dans la journée.
- Décision : D-147, proposée (une carte à réviser n'a pas sa propre table).
- Nouveaux réglages : `AGAIN_MINUTES`, `FSRS_RETENTION`.
- Limite : CA-101 (journée à 2 h UTC) est prouvé par les tests de l'API, pas dans le navigateur.
- Commit / PR : `feat(review): review a deck [#10]`.

### 2026-12-20 · Lot 1 · Créer un deck et ses premières cartes

- Fait : sans compte, on crée un deck et ses cartes, et on les retrouve après un redémarrage. Premières tables (migration `0002`), session sans compte, écriture refusée si elle vient d'un autre site.
- Tests dans un vrai navigateur, sur ordinateur et sur téléphone : `make test-e2e`, lancé aussi par la CI.
- Nouveaux réglages : `ANONYMOUS_ENABLED`, `SESSION_DAYS`, `DECK_NAME_MAX_CHARS`, `CARD_FIELD_MAX_CHARS`.
- Découpage complété : éditeur avec aperçu et suppression simple au lot 5, limite du nombre de requêtes au lot 10.
- Reste : la barre de navigation arrive avec l'écran « Réviser » (lot 4), la mise en forme du texte au lot 5.
- Commit / PR : `feat(decks): create a deck and its first cards [#9]`, branche `feat/create-deck`.

### 2026-12-20 · Phase 5, découpage en lots

- Fait : `lots.md`, 29 lots en 4 versions (réviser seul, partager, la classe, ouvrir au public), avec parcours, critères, dépendances et écrans. Couverture des critères contrôlée par script.
- Plus que les 5 ou 6 lots habituels, car la première version a 104 critères.
- Issues GitHub : une par lot de la V1, FlorianCcj/learning-app#9 à #18. Pas d'issue pour les lots 11 à 29, qui peuvent encore bouger ; `lots.md` les garde.
- Reste : D-146 à valider avant le lot 3.
- Commit / PR : branche `docs/lots`.

### 2026-12-20 · Decks à importer et skill questionnaire-pdf

- Fait : 24 decks publics dans `decks/public/`, dont ISO 42001 (1 049 cartes, avec des questions d'examen). Skill `questionnaire-pdf` : d'un PDF à un deck CSV, essayé sur un PDF de 15 pages.
- Reste : P-6, la couverture de ces decks n'est pas mesurée. Les cartes viennent de sources publiques, pas des normes payantes.
- Commit / PR : branche `docs/deck-import-format`.

### 2026-12-20 · Format d'import CSV

- Fait : spec du format (`docs/specs/format-import.md`), intention et critères CA-104 à CA-106. Cas limites essayés dans Anki. L'import n'est pas encore codé.
- Décision : D-146, à valider. Pour plus tard : P-6, finir la couverture des decks.
- Commit / PR : branche `docs/deck-import-format`.

### 2026-12-20 · Phase 4, étape 4 : règles du projet

- Fait : une règle par couche de l'API, et deux vérifications de plus pour le site. Chaque commande a été essayée sur le code, puis sur une copie qui contient la faute.
- Corrigé : après un retour à la version précédente, l'app refusait de démarrer sur une base déjà mise à jour. Chaque migration est maintenant appliquée, défaite et réappliquée par les tests.
- Décision : D-145.
- Reste : phase 5, découpage en lots.
- Commit / PR : branche `feat/migration-rollback`.

### 2026-12-20 · Phase 4, étape 3 : design system

- Fait : bouton, champ, carte, badge et icônes dans `web/components/ui`, à partir des styles choisis (D-48) et de la revue UX (D-105). Page `/design`, en développement seulement. Contraste des six thèmes contrôlé par `make check`.
- Un thème peut s'afficher dans la page d'un autre, pour l'aperçu des styles (D-78).
- Reste : règles par couche.
- Commit / PR : FlorianCcj/learning-app#5.

### 2026-12-20 · Phase 4, étape 2 : architecture du site

- Fait : une seule adresse (`/api` relayé par `web/proxy.ts`), types générés depuis le contrat (`make contract`), CSP à nonce, français et anglais. La page d'exemple de Next.js est remplacée par une page d'attente.
- Reste : composants, règles par couche. `vercel.json` viendra en phase 8.
- Commit / PR : FlorianCcj/learning-app#4.

### 2026-12-20 · Phase 4, étape 1 : architecture de l'API

- Fait : couches du TAD, chacune avec un exemple et un test ; imports interdits contrôlés ; configuration qui refuse de démarrer si elle ouvre une faille ; base SQLite, migrations, `make test-turso` (mêmes tests sur le serveur de Turso).
- Décision : D-144.
- Reste : architecture du site, composants, règles par couche. Rien n'a été essayé avec un vrai compte Turso.
- Commit / PR : FlorianCcj/learning-app#3.

### 2026-12-20 · Phase 3, architecture technique

- Fait : TAD (`docs/specs/tad.md`). Pas de CDC ni de CDR : l'intention, ses critères numérotés et le skill `e2e` en tiennent lieu (D-124).
- Décisions : D-124 à D-143, dont Vercel et Turso pour commencer (D-140, D-141). Essayé avant d'être retenu : la CSP à nonce, l'envoi d'un gros fichier, les réglages de FSRS, Turso avec SQLAlchemy.
- Reste : contrat de traitement des données ou serveur en France avant d'ouvrir à de vrais élèves ; avis juridique avant la production.
- Commit / PR : branche `docs/tad`.

### 2026-12-20 · Phase 2, outils et dépôt

- Fait : commandes de vérification, CI, README, version lisible dans l'image, l'API et le site (D-122), conteneurs sans root, en-têtes de sécurité.
- Décision : D-123. L'image du site passe d'Alpine à Debian (`node:26-slim`) : un correctif de `busybox` n'était pas encore publié pour Alpine 3.25.
- Reste : la version s'affiche en bas du site en attendant l'écran « Moi > Réglages » (CA-100). La CSP autorise les scripts en ligne, à revoir dans le TAD.
- Commit / PR : branche `chore/project-setup`. La phase 1 est fusionnée dans `dev` (FlorianCcj/learning-app#1).

### 2026-12-20 · Reprise du projet et phase 1, intention

- Fait : intention relue et complétée. Aucune question ouverte ne bloque la suite ; Q-5 (stockage) est reportée.
- Décision : D-93 à D-122, voir `docs/DECISIONS.md`.
- À faire confirmer juridiquement avant la mise en production : lien de lecture sans compte (D-97), suivi de classe et progression partagée par défaut pour des mineurs (D-108, D-115).
- Commit / PR : branche `feat/spec-and-themes`, PR vers `dev` à ouvrir.
