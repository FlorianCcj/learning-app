# User Stories — Learning App

> One story = one shippable slice, written to be executed by an agent.
> Id format: `s<number>-<short-slug>` — reused in every pipeline file and in the branch name.
> **Next unused number: s55.** `s30` et `s54` sont pris par des corrections (`docs/tickets/`).

## Lire l'état des stories

- **s01 à s29 sont livrées** : fusionnées dans `dev` par la PR 20, pas encore en production. État : « merged — production not evidenced ». Elles ont été faites avant ces fichiers : pas de recherche, de plan ni de revue à leur nom, et il n'en manque pas. Aucune commande du cycle n'est à lancer dessus.
- **s31 à s45 restent à faire** : voir « Reste à faire ». L'état de la relecture est dans `docs/reviews/stories.md`.
- **s46 à s50 et s52 sont livrées** : fusionnées dans `dev`, pas encore en production.
- **s51 et s53 restent à faire** : voir « Se connecter sans Google ». La mise en ligne n'attend plus aucune story ; ce qui la bloque encore est dans « Open points » de `docs/deployment.md`.
- Une story peut commencer dès que ses dépendances sont fusionnées dans `dev`.
- Six critères de stories livrées restent ouverts :
  - AC5 de `s04-choose-session` (CA-09) : « Réviser quand même » n'est pas proposé partout ([issue 64](https://github.com/FlorianCcj/learning-app/issues/64)) ;
  - AC2 de `s08-phone-offline`, installer l'app sur de vrais téléphones (CA-99) : il se vérifie en ligne, voir « Open points » de `docs/deployment.md` ;
  - AC5 de `s15-notifications` (CA-48) : la perte d'un accès par un groupe ou un dossier n'est pas annoncée ([issue 59](https://github.com/FlorianCcj/learning-app/issues/59)) ;
  - AC1 de `s27-export-data` (CA-52) : l'export oublie les decks dont je suis propriétaire ([issue 61](https://github.com/FlorianCcj/learning-app/issues/61)) ;
  - AC3 de `s29-delete-account` (CA-85) : l'ancienneté d'un accès reçu par un dossier ou un groupe n'est pas comptée ([issue 63](https://github.com/FlorianCcj/learning-app/issues/63)) ;
  - AC4 de `s29-delete-account` (CA-87) : un groupe est effacé au lieu d'être proposé ([issue 58](https://github.com/FlorianCcj/learning-app/issues/58)).
- Chaque CA-xx est dans la ligne `Source` d'une seule story, son texte complet est dans `docs/prd.md`. Un CA est terminé quand tous les critères qui le citent sont cochés. CA-89 et CA-90 (images et sons) sont pour plus tard.

## V1 · Réviser seul

### Story s01-create-first-deck — Créer un deck et ses premières cartes

Source: `docs/prd.md`, CA-01, CA-29, CA-91
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Sans compte, j'ouvre l'app, je crée un deck et j'y ajoute des cartes recto/verso. Je les retrouve dans la liste de mes decks, même après un redémarrage de l'app. Cette story installe aussi les tests dans un vrai navigateur (Playwright, dossier `e2e/`).

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné une session sans compte, quand je crée un deck et que j'y ajoute une carte recto/verso, alors je retrouve le deck dans ma liste et la carte dans le deck. (CA-01)
- [x] AC2 — Étant donné le deck d'une autre session, quand j'appelle son adresse dans l'app ou dans l'API, alors l'accès est refusé et rien ne dit que ce deck existe. (CA-01)
- [x] AC3 — Étant donné un deck et ses cartes, quand l'app redémarre, alors ils sont toujours là. (CA-29)
- [x] AC4 — Étant donné un dépôt tout juste récupéré, quand je lance la commande unique de la documentation, alors toute l'app démarre et je crée un deck ; la CI utilise la même commande. (CA-91)

#### Dependencies
Aucune

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Se repérer dans l'app », « Créer un deck et sa première carte »
- Issue : [#9](https://github.com/FlorianCcj/learning-app/issues/9)

### Story s02-review-cards — Réviser ses cartes

Source: `docs/prd.md`, CA-04, CA-05, CA-08, CA-58, CA-101
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je lance la révision d'un deck. Je vois le recto, je demande le verso, je note la carte, et l'app décide quand elle revient. Je peux annuler ma dernière note et tout faire au clavier.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné une carte à réviser, quand je la vois, alors seul le recto est affiché ; quand je demande la réponse, alors le verso et les quatre notes (à revoir, difficile, bien, facile) apparaissent. (CA-04)
- [x] AC2 — Étant donné des cartes dans le même état, quand je donne à chacune une note différente, alors elles reviennent dans l'ordre à revoir, difficile, bien, facile ; « bien » et « facile » donnent un intervalle plus long que le précédent. (CA-05)
- [x] AC3 — Étant donné une carte que je viens de noter, quand j'annule ma dernière note, alors la carte me revient avec ses intervalles d'avant. (CA-08)
- [x] AC4 — Étant donné une session, quand je n'utilise que le clavier, alors je la termine ; un lecteur d'écran annonce la réponse quand je la demande. (CA-58)
- [x] AC5 — Étant donné une carte notée à 1 h 59 UTC puis à 2 h 01 UTC, quand l'app compte mes journées, alors la première note est pour la veille et la seconde pour la nouvelle journée. (CA-101)
- [x] AC6 — Étant donné une progression, quand l'app redémarre, alors elle est intacte. (CA-29)

#### Dependencies
s01-create-first-deck

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Faire sa révision du jour », « Réviser et saisir sur ordinateur »
- Issue : [#10](https://github.com/FlorianCcj/learning-app/issues/10)

### Story s03-import-csv-markdown — Importer un fichier CSV ou Markdown

Source: `docs/prd.md`, CA-24, CA-26, CA-27, CA-92, CA-93
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je choisis un fichier, l'app m'en montre un aperçu, je confirme, et un rapport me dit ce qui a été créé ou refusé. Je peux importer dans un nouveau deck ou compléter un deck existant. Les étiquettes du fichier sont signalées comme non reprises ; la story s06-tags les reprendra. Format : [docs/specs/format-import.md](specs/format-import.md).

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné un fichier CSV avec des lignes valides et des lignes fausses, quand je l'importe, alors chaque ligne valide devient une carte et le rapport liste les lignes refusées avec leur raison. (CA-26)
- [x] AC2 — Étant donné un fichier CSV avec des lignes d'en-tête, quand j'ouvre l'aperçu, alors il propose le nom du deck et le séparateur lus dans le fichier, que je peux changer, et aucun en-tête ne devient une carte. (CA-104)
- [x] AC3 — Étant donné un deck qui a déjà des cartes et une progression, quand j'y importe un second fichier, alors ses cartes s'ajoutent, et ni les cartes déjà là ni la progression ne changent. (CA-27)
- [x] AC4 — Étant donné un deck que je ne peux pas modifier, quand j'essaie d'y importer un fichier, alors l'import est refusé, API comprise. (CA-27)
- [x] AC5 — Étant donné un fichier déjà importé, quand je l'importe de nouveau dans le même deck, alors aucune carte n'est ajoutée et le rapport signale les doublons. (CA-24)
- [x] AC6 — Étant donné un fichier Markdown, quand je l'importe, alors chaque `##` devient un recto et le texte qui suit son verso, sous-titres compris ; le `#` est proposé comme nom du deck et le texte avant le premier `##` est signalé. (CA-92)
- [x] AC7 — Étant donné un fichier trop gros ou dans un autre encodage, quand je l'importe, alors le premier est refusé avec la limite réelle ; le second est converti, accents compris, ou refusé avec une explication s'il n'est pas reconnu. (CA-93)

#### Dependencies
s01-create-first-deck ; D-146

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Importer un fichier CSV », « Importer en plusieurs fois dans le même deck », « Importer un fichier Markdown », « Fichier refusé ou à convertir »
- Issue : [#11](https://github.com/FlorianCcj/learning-app/issues/11)

### Story s04-choose-session — Choisir sa session de révision

Source: `docs/prd.md`, CA-09, CA-10, CA-11, CA-63, CA-64, CA-72
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je choisis entre la révision du jour, apprendre et bachoter, et la taille de ma session. Je vois où j'en suis dans chaque deck, et je mets de côté une carte qui me gêne.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné 300 cartes à échéance, quand je choisis une session de 20, alors les plus près d'être oubliées me sont proposées et les 280 autres restent à échéance. (CA-64)
- [x] AC2 — Étant donné une révision du jour finie, ou un deck qui n'a que des cartes nouvelles, quand l'app me propose d'apprendre 20 cartes nouvelles et que je change ce nombre, alors il est repris la fois suivante. (CA-63)
- [x] AC3 — Étant donné des cartes nouvelles et des cartes fragiles, quand je choisis « Apprendre », alors les nouvelles passent d'abord, puis les fragiles, dans la limite de la taille choisie. (CA-10)
- [x] AC4 — Étant donné un deck que je bachote, quand je note une carte « à revoir » ou « difficile », alors elle revient dans la session jusqu'à « bien » ou « facile », et l'intervalle global d'une carte qui n'était pas à échéance ne change pas. (CA-11)
- [ ] AC5 — Étant donné un deck qui présente 0 carte, quand je demande à le réviser, alors ses cartes me sont proposées, sauf les suspendues. (CA-09)
- [x] AC6 — Étant donné une carte, quand je la suspends pour moi, alors elle ne m'est plus proposée ; quand je la réactive, alors elle reprend sa progression ; quand je la remets à zéro, alors elle redevient nouvelle. (CA-06)
- [x] AC7 — Étant donné mes decks, quand j'ouvre la liste, alors chacun affiche son nombre de cartes ; sa page dit combien sont nouvelles, fragiles et acquises pour moi. (CA-72)

#### Dependencies
s02-review-cards

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Choisir comment je révise », « Choisir ce que je révise », « Reprendre après une absence, continuer sans réseau », « Suspendre une carte, remettre sa progression à zéro », « Retrouver et réactiver une carte suspendue »
- Issue : [#12](https://github.com/FlorianCcj/learning-app/issues/12)

### Story s05-cloze-and-two-way-cards — Écrire des cartes à trous et dans les deux sens

Source: `docs/prd.md`, CA-03, CA-16
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** En créant une carte, je choisis son type : recto/verso, dans les deux sens ou à trous. Je peux changer d'avis plus tard, et l'app me prévient de l'effet sur la progression.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné une carte dans les deux sens, quand je révise, alors elle donne deux cartes à réviser, planifiées séparément. (CA-03)
- [x] AC2 — Étant donné une carte à trois trous, quand je révise, alors elle donne une carte à réviser par trou. (CA-03)
- [x] AC3 — Étant donné une carte à trous qui a un complément, quand je la révise, alors il n'apparaît qu'avec la réponse. (CA-02)
- [x] AC4 — Étant donné une carte déjà créée, quand je change son type, alors un message me prévient pendant l'édition que la progression repartira de zéro, et c'est le cas après l'enregistrement. (CA-16)
- [x] AC5 — Étant donné une carte que j'écris, quand j'utilise la barre d'outils ou le Markdown, alors un aperçu montre les deux faces mises en forme, et aucun script contenu dans le texte ne s'exécute. (D-49)
- [x] AC6 — Étant donné un deck ou une carte que j'ai créés et que je suis seul à utiliser, quand je les supprime et que je confirme, alors ils disparaissent ; pour une autre personne, c'est refusé, API comprise. (D-21)

#### Dependencies
s02-review-cards

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Écrire une carte à trous ou dans les deux sens »
- Issue : [#13](https://github.com/FlorianCcj/learning-app/issues/13)

### Story s06-tags — Trier et réviser par étiquette

Source: `docs/prd.md`, CA-49, CA-95, CA-104
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je pose des étiquettes personnelles sur mes decks et mes cartes, ou je les reprends du fichier importé. Je révise ensuite un seul thème.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné une étiquette posée sur un deck et sur la carte d'un autre deck, quand je révise cette étiquette, alors seules les cartes qui la portent, ou dont le deck la porte, me sont proposées. (CA-49)
- [x] AC2 — Étant donné une carte présente par son deck et par une étiquette, quand je lance la session, alors elle n'y est comptée et proposée qu'une fois. (CA-95)
- [x] AC3 — Étant donné un fichier CSV qui porte des étiquettes, quand je l'importe, alors l'aperçu me les propose, je peux les changer, et elles sont posées sur le deck et les cartes. (CA-104)
- [x] AC4 — Étant donné un fichier sans en-tête, ou avec une clé inconnue, quand je l'importe, alors l'import réussit et la clé inconnue est signalée dans le rapport. (CA-104)

#### Dependencies
s03-import-csv-markdown et s04-choose-session

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Trier et réviser avec une étiquette »
- Issue : [#14](https://github.com/FlorianCcj/learning-app/issues/14)

### Story s07-prepare-exam — Préparer un examen

Source: `docs/prd.md`, CA-12
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je crée un examen avec une date et des decks. L'app me dit combien de cartes réviser par jour, puis tout redevient normal après la date.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné des decks à savoir, quand je crée un examen avec une date, alors l'app m'annonce la charge par jour. (CA-12)
- [x] AC2 — Étant donné un examen en cours, quand je note ses cartes, alors aucune n'est planifiée après la date. (CA-12)
- [x] AC3 — Étant donné un examen dont la date est passée, quand je révise, alors ses cartes ont repris leur rythme normal. (CA-12)

#### Dependencies
s04-choose-session

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Choisir comment je révise »
- Issue : [#15](https://github.com/FlorianCcj/learning-app/issues/15)

### Story s08-phone-offline — Réviser sur téléphone, même sans réseau

Source: `docs/prd.md`, CA-71, CA-99
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** J'installe l'app sur l'écran d'accueil de mon téléphone et je révise dans les transports. Si le réseau coupe, je continue ma session et mes notes partent au retour du réseau.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné un écran de 375 px de large, quand je crée une carte et que je révise, alors rien ne défile horizontalement. (CA-99)
- [ ] AC2 — Étant donné un iPhone et un téléphone Android, quand j'installe l'app sur l'écran d'accueil, alors elle s'ouvre comme une app. À essayer sur de vrais appareils. (CA-99)
- [x] AC3 — Étant donné une session commencée, quand le réseau coupe, alors je continue à noter, et l'app dit combien de notes attendent. (CA-71)
- [x] AC4 — Étant donné des notes en attente, quand le réseau revient, alors chacune compte une seule fois, même si elle est envoyée deux fois. (CA-71)

#### Dependencies
s02-review-cards

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Reprendre après une absence, continuer sans réseau »
- Issue : [#16](https://github.com/FlorianCcj/learning-app/issues/16)

### Story s09-settings — Régler l'app

Source: `docs/prd.md`, CA-57, CA-62, CA-100
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Dans « Moi > Réglages », je choisis le style, le mode clair ou sombre et la langue. J'y lis aussi la version de l'app.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné un navigateur en français, ou dans une langue autre que le français et l'anglais, quand j'ouvre l'app pour la première fois, alors elle est en français dans le premier cas, en anglais dans le second. (CA-57)
- [x] AC2 — Étant donné l'app en français, quand je choisis l'anglais, alors toute l'interface suit, mes cartes ne changent pas et mon choix est gardé. (CA-57)
- [x] AC3 — Étant donné le style Cahier en mode sombre, quand je recharge la page, alors le tableau noir s'affiche sans flash. (CA-62)
- [x] AC4 — Étant donné le mode Système, quand mon système change de thème, alors l'app suit. (CA-62)
- [x] AC5 — Étant donné une même construction, quand je lis la version dans l'image Docker, dans l'API et dans les réglages, alors les trois sont égales, commit compris ; si le site et l'API diffèrent, les réglages montrent les deux. (CA-100)

#### Dependencies
s01-create-first-deck

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Choisir son style », « Changer de langue »
- Issue : [#17](https://github.com/FlorianCcj/learning-app/issues/17)

### Story s10-google-sign-in — Se connecter avec Google

Source: `docs/prd.md`, CA-41, CA-42, CA-61, CA-96
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** J'ai essayé l'app sans compte et je veux garder mon travail. Je me connecte avec Google, je déclare avoir l'âge minimum, je choisis un pseudonyme, et je retrouve mes decks. En local et en CI, un faux Google permet de tout tester hors ligne.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné une première connexion, quand je ne donne pas de pseudonyme, ou un pseudonyme déjà pris, alors je ne peux pas continuer ; sans nom ni prénom, je peux. (CA-41)
- [x] AC2 — Étant donné une première connexion, quand je ne déclare pas avoir l'âge minimum, alors aucun compte n'est créé et rien de mon compte Google n'est gardé. (CA-42)
- [x] AC3 — Étant donné des decks et une progression créés sans compte, quand je me connecte, alors ils sont sur mon compte. (CA-54)
- [x] AC4 — Étant donné une session sans compte, quand elle approche de son effacement ou du nombre maximal de cartes, alors l'app m'avertit avant ; elle me dit une seule fois que vider le navigateur fait perdre mes decks. (CA-96)
- [x] AC5 — Étant donné une configuration de production sans authentification, ou avec le faux Google, quand l'app démarre, alors elle refuse et dit pourquoi. (CA-61)
- [x] AC6 — Étant donné trop de requêtes d'une même session ou d'une même adresse IP, quand une nouvelle arrive, alors elle est refusée pour un temps, et l'adresse IP n'est jamais gardée en clair. (D-134)

#### Dependencies
s02-review-cards

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Essayer l'app sans compte, puis se connecter », « Créer son compte et choisir son pseudonyme »
- Issue : [#18](https://github.com/FlorianCcj/learning-app/issues/18)

## V2 · Partager

### Story s11-share-deck — Partager un deck avec une personne

Source: `docs/prd.md`, CA-13, CA-14, CA-40, CA-44, CA-45
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je partage un deck en lecture ou en édition, en saisissant un pseudonyme ou une adresse. La personne le trouve dans ses decks, l'ajoute à ses révisions et garde sa propre progression.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné un pseudonyme exact, quand je partage un deck avec lui, alors la personne y a accès et je ne vois pas son e-mail. (CA-45)
- [x] AC2 — Étant donné un deck partagé avec moi en lecture, quand je l'ouvre, alors je le révise avec ma propre progression et je vois les modifications de son auteur ; toute modification de ma part est refusée, API comprise. (CA-14)
- [x] AC3 — Étant donné un deck partagé avec moi, quand je ne l'ai pas ajouté à mes révisions, alors il n'y apparaît pas ; quand je l'ajoute, alors il y apparaît. (CA-13)
- [x] AC4 — Étant donné une adresse sans compte, quand je partage un deck avec elle, alors le message est le même qu'avec un compte ; à sa première connexion, la personne a accès au deck, sauf si l'invitation est périmée, et l'adresse est alors effacée. (CA-40)
- [x] AC5 — Étant donné des droits, des decks et une progression, quand je change de pseudonyme, alors ils ne changent pas et les autres voient le nouveau. (CA-44)

#### Dependencies
s04-choose-session et s10-google-sign-in

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Partager un deck avec une camarade »

### Story s12-delegate-rights — Déléguer des droits sur un deck

Source: `docs/prd.md`, CA-06, CA-07, CA-18, CA-37
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je confie la gestion ou la propriété de mon deck à quelqu'un, qui peut le partager à son tour. Personne ne peut donner plus que son propre droit, ni me retirer mon deck.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné le droit de gestion sur un deck, quand je le partage, alors je donne au plus mon propre droit ; ajouter un propriétaire ou supprimer le deck m'est refusé, API comprise. (CA-18)
- [x] AC2 — Étant donné un propriétaire que j'ai ajouté, quand il gère le deck, alors il partage et ajoute des propriétaires, mais il ne peut ni me retirer ni supprimer le deck. (CA-37)
- [x] AC3 — Étant donné le droit de gestion, quand je suspends une carte pour tous, alors elle n'est plus proposée à aucun de ceux qui ont accès au deck. (CA-07)
- [x] AC4 — Étant donné le seul droit d'édition, quand je veux suspendre une carte pour tous, alors c'est refusé, et je peux la suspendre pour moi. (CA-07)
- [x] AC5 — Étant donné un deck que nous sommes deux à réviser, quand je suspends une carte pour moi ou que je la remets à zéro, alors rien ne change pour l'autre personne. (CA-06)

#### Dependencies
s04-choose-session et s11-share-deck

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Déléguer sans dépasser son droit », « Suspendre une carte, remettre sa progression à zéro »

### Story s13-manage-cards — Corriger des cartes que d'autres révisent

Source: `docs/prd.md`, CA-15, CA-69, CA-70, CA-74
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je cherche des cartes dans mon deck, j'en sélectionne plusieurs et je les corrige, je les déplace ou je les supprime. Avant d'enregistrer, l'app me dit qui repartira de zéro.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné une carte que d'autres révisent, quand je l'enregistre en « correction mineure », alors chacun garde sa progression ; en « changement de sens », alors elle repart de zéro pour tous, moi compris. (CA-15)
- [x] AC2 — Étant donné cinq cartes sélectionnées, quand je les corrige d'un coup, alors « changement de sens » est choisi et l'app dit combien de personnes repartiront de zéro ; je peux choisir « correction mineure » pour l'une d'elles. (CA-74)
- [x] AC3 — Étant donné trois cartes trouvées par une recherche, quand je les supprime, alors elles reviennent si j'annule à temps ; une carte que je n'ai pas le droit de supprimer est gardée, avec la raison. (CA-69)
- [x] AC4 — Étant donné deux decks que je gère, quand je déplace une carte de l'un à l'autre, alors ceux qui ont accès aux deux gardent leur progression. (CA-70)

#### Dependencies
s11-share-deck

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Modifier une carte que d'autres révisent », « Gérer les cartes d'un deck »

### Story s14-share-card-copy-deck — Partager une carte, copier un deck

Source: `docs/prd.md`, CA-19, CA-94
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je donne une seule carte sans montrer le reste de mon deck. Quand un deck partagé me plaît, j'en fais une copie à moi, que je modifie librement.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné une carte partagée seule avec moi, quand j'ouvre « Cartes partagées avec moi », alors je la trouve et je la révise. (CA-19)
- [x] AC2 — Étant donné cette même carte, quand j'essaie de voir le reste de son deck, alors c'est refusé, API comprise. (CA-19)
- [x] AC3 — Étant donné un deck que je peux lire, quand je le copie, alors la copie m'appartient, mentionne son origine, démarre sans progression et ne porte pas les étiquettes personnelles de son auteur. (CA-94)
- [x] AC4 — Étant donné ma copie, quand l'original change, alors elle ne change pas. (CA-94)

#### Dependencies
s06-tags et s11-share-deck

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Partager une seule carte », « Copier une carte dans un de mes decks »

### Story s15-notifications — Être prévenu de ce qui change

Source: `docs/prd.md`, CA-23, CA-48, CA-75, CA-84
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Une cloche me montre ce qui a changé, et un historique garde tout. Je choisis les types que je veux recevoir. Si je vois une erreur dans une carte que je ne peux pas modifier, je la signale.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné une notification, quand je la lis, alors elle quitte la cloche et reste dans l'historique à sa date ; l'historique se filtre par type. (CA-84)
- [x] AC2 — Étant donné une notification sur un objet auquel je n'ai plus accès, quand je la retrouve, alors son texte reste lisible et n'ouvre plus rien. (CA-84)
- [x] AC3 — Étant donné un type de notification, quand je le désactive, alors l'app ne me montre plus celles de ce type. (CA-23)
- [x] AC4 — Étant donné un type qui ne se désactive pas, quand j'ouvre les réglages, alors son interrupteur est activé et bloqué, et un point d'information, accessible au clavier, dit pourquoi. (CA-23)
- [ ] AC5 — Étant donné un deck auquel je perds l'accès, quand il m'est rendu, alors j'avais été prévenu de la perte et je retrouve ma progression. (CA-48)
- [x] AC6 — Étant donné la seule lecture d'un deck, quand je signale une erreur dans une carte avec un mot, alors ceux qui peuvent modifier la carte le reçoivent avec mon pseudonyme, et je suis prévenu quand c'est traité. (CA-75)

#### Dependencies
s11-share-deck

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Choisir ses notifications », « Signaler une erreur dans une carte »

### Story s16-delete-restore-deck — Supprimer un deck et le récupérer

Source: `docs/prd.md`, CA-21, CA-22, CA-60
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je supprime un deck partagé, tout de suite ou à une date annoncée. Les autres sont prévenus, ont le temps de le copier, et retrouvent leurs propres cartes. Je peux changer d'avis avant la date.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné un deck partagé, quand je le supprime en différé, alors ceux qui y avaient accès sont prévenus, le voient encore avec sa date d'effacement et peuvent le copier. (CA-21)
- [x] AC2 — Étant donné une suppression différée, quand le délai passe, alors le deck est effacé et les copies restent. (CA-21)
- [x] AC3 — Étant donné une suppression différée, quand je l'annule avant la date, alors le deck revient avec ses droits et la progression de chacun. (CA-60)
- [x] AC4 — Étant donné un deck partagé où quelqu'un a ajouté ou modifié 6 cartes, quand je le supprime tout de suite, alors plus personne n'y a accès, et cette personne trouve dans sa corbeille un deck de ces 6 cartes, qu'elle peut copier. (CA-22)

#### Dependencies
s12-delegate-rights, s14-share-card-copy-deck et s15-notifications

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Supprimer un deck »

### Story s17-share-folder — Partager un dossier

Source: `docs/prd.md`, CA-31, CA-32, CA-33, CA-35, CA-36
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je partage une étiquette, elle devient un dossier : ceux à qui je la donne ont accès à ce qu'elle contient. J'arrête le partage quand je veux.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné mon étiquette personnelle « à revoir » sur un deck partagé avec moi, quand son créateur ou un autre lecteur regarde ce deck, alors il ne la voit pas, API comprise. (CA-31)
- [x] AC2 — Étant donné une étiquette qui contient un deck que je ne gère pas, quand je veux la partager, alors l'app refuse et me liste ce deck. (CA-32)
- [x] AC3 — Étant donné un dossier partagé, quand je veux y ranger un deck que je ne gère pas, ou un deck quelconque sans le droit d'édition sur le dossier, alors c'est refusé, API comprise. (CA-33)
- [x] AC4 — Étant donné un dossier partagé, quand je cesse de le partager, alors ceux qui y avaient accès le perdent et les decks qu'ils y avaient rangés en sortent. (CA-35)
- [x] AC5 — Étant donné mon étiquette « Maths », quand @alice_d me partage la sienne, alors je vois « Maths » et « @alice_d · Maths ». (CA-36)

#### Dependencies
s06-tags et s12-delegate-rights

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Partager une étiquette : elle devient un dossier », « Ranger un deck dans un dossier partagé », « Cesser de partager un dossier », « Une étiquette et un dossier du même nom »

### Story s18-manage-follow-folder — Gérer et suivre un dossier

Source: `docs/prd.md`, CA-20, CA-34, CA-65, CA-106
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je confie la gestion de mon dossier sans donner celle de mes decks. Quand je suis un dossier, les nouveaux decks qu'on y range entrent dans mes révisions. Pour chaque carte, je vois qui y a accès et par quel chemin.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné Hugo, à qui je donne la gestion du dossier « Maths », quand il l'utilise, alors il le partage et modifie les cartes des decks rangés dedans ; publier ces decks, les partager seuls ou suspendre leurs cartes pour tous lui est refusé. (CA-34)
- [x] AC2 — Étant donné un dossier ajouté à mes révisions, quand on y range un nouveau deck, alors il entre dans mes révisions, j'en suis prévenu et je peux l'en retirer. (CA-65)
- [x] AC3 — Étant donné un dossier ajouté à mes révisions, quand j'ouvre ma révision, alors les decks qu'il contient y sont. (CA-13)
- [x] AC4 — Étant donné une carte, quand j'ouvre ses accès, alors je vois qui y a accès directement, par son deck ou par un dossier. (CA-20)
- [x] AC5 — Étant donné un fichier dont une étiquette a le nom d'un de mes dossiers partagés, quand je l'importe, alors rien n'est rangé dans le dossier, personne n'obtient d'accès, et le rapport le signale. (CA-106)

#### Dependencies
s03-import-csv-markdown, s14-share-card-copy-deck, s15-notifications et s17-share-folder

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Ranger un deck dans un dossier partagé », « Choisir ce que je révise », « Déléguer sans dépasser son droit »

### Story s19-reading-link — Donner un lien de lecture

Source: `docs/prd.md`, CA-68, CA-102
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je crée un lien limité et révocable vers un deck ou un dossier. Celui qui l'ouvre révise sans compte, puis garde sa progression s'il se connecte.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné un lien de lecture, quand je l'ouvre sans compte, alors je révise le deck et ma progression est gardée dans ma session ; le modifier ou voir le catalogue est refusé, et le copier demande de se connecter. (CA-68)
- [x] AC2 — Étant donné un lien limité en nombre d'utilisations, quand je reviens avec le même navigateur, alors cela ne compte pas une seconde fois. (CA-68)
- [x] AC3 — Étant donné un lien révoqué ou périmé, ou l'usage sans compte désactivé, quand j'ouvre le lien, alors je n'ai pas accès au deck. (CA-68)
- [x] AC4 — Étant donné une carte révisée par le lien et déjà révisée par mon compte, quand je me connecte, alors mon compte garde sa progression sur cette carte et reprend celle de la session sur les autres. (CA-102)

#### Dependencies
s14-share-card-copy-deck et s17-share-folder

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Essayer l'app sans compte, puis se connecter »

## V3 · La classe

### Story s20-create-group — Créer un groupe et y inviter

Source: `docs/prd.md`, CA-43, CA-46, CA-47, CA-82, CA-83
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je crée un groupe avec son nom et une liste de personnes à inviter. Chacune accepte ou refuse. Je nomme un modérateur, qui invite et retire des membres à ma place.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné un nom et une liste de personnes, quand je crée un groupe, alors il existe, les invitations partent et aucun lien n'est créé. (CA-82)
- [x] AC2 — Étant donné une liste de 28 pseudonymes et adresses, quand je la colle, alors l'aperçu montre les personnes à inviter, les doublons et les lignes non reconnues, sans dire si une adresse a un compte ; après confirmation, seules les lignes valides reçoivent une invitation. (CA-43)
- [x] AC3 — Étant donné une invitation, quand j'ouvre « Moi > Groupes », alors je l'y trouve, même si j'ai désactivé cette notification ; si je refuse ou si elle expire, les responsables voient « sans suite » dans les deux cas. (CA-83)
- [x] AC4 — Étant donné un modérateur, quand il gère le groupe, alors il invite des personnes et retire des membres. (CA-46)
- [x] AC5 — Étant donné un simple membre, quand il veut inviter quelqu'un, alors c'est refusé, API comprise. (CA-47)

#### Dependencies
s11-share-deck et s15-notifications

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Préparer sa classe », « Gérer un groupe », « Nommer un modérateur »

### Story s21-share-with-group — Partager avec un groupe

Source: `docs/prd.md`, CA-17, CA-30, CA-59
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je range mes decks dans le dossier « 2nde » et je le donne au groupe « élève-2nde ». Chaque élève qui a accepté l'invitation y a accès, y compris aux decks que j'ajoute plus tard.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné des decks importés et rangés dans le dossier « 2nde », quand je le partage en lecture avec le groupe « élève-2nde », alors chaque élève qui a accepté les retrouve dans « Decks » et les ajoute à ses révisions. (CA-30, CA-59)
- [x] AC2 — Étant donné ce partage, quand je range un nouveau deck dans « 2nde », alors les élèves le voient ; quand un élève est retiré du groupe, alors il ne voit plus ces decks. (CA-30)
- [x] AC3 — Étant donné un groupe « prof-maths » dont je suis modérateur, quand je lui donne l'édition sur mon deck, alors chaque membre modifie les cartes ; celui qui est retiré, ou qui part, perd ce droit. (CA-17)
- [x] AC4 — Étant donné une personne invitée qui n'a pas accepté, quand elle cherche les decks du groupe, alors elle n'y a aucun accès, API comprise ; quand elle accepte, alors elle y a accès. (CA-83)
- [x] AC5 — Étant donné un modérateur du groupe, quand il veut modifier les decks partagés avec lui ou en donner les droits, alors c'est refusé. (CA-46)
- [x] AC6 — Étant donné un simple membre, quand il veut partager un deck avec le groupe, alors c'est refusé, API comprise. (CA-47)

#### Dependencies
s18-manage-follow-folder et s20-create-group

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Préparer sa classe », « Faire vivre la classe pendant l'année »

### Story s22-join-group-by-code — Entrer dans un groupe par un lien ou un code

Source: `docs/prd.md`, CA-39, CA-66, CA-67, CA-81
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** J'affiche un code en classe, les élèves le saisissent et entrent dans le groupe sur une seule page. Chacun choisit s'il montre son nom aux responsables.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné un groupe, quand je crée un lien depuis sa page, alors je le limite en utilisations, en date ou les deux, et je peux le révoquer. (CA-66, CA-82)
- [x] AC2 — Étant donné un lien limité à 30 utilisations et à 7 jours, quand une 31e personne l'ouvre, ou quelqu'un après la date ou la révocation, alors l'entrée est refusée. (CA-66)
- [x] AC3 — Étant donné un lien « avec validation », quand une personne l'utilise, alors elle n'entre qu'après l'accord d'un responsable, et une demande refusée rend sa place ; « sans validation », elle entre tout de suite. (CA-66)
- [x] AC4 — Étant donné un code valide, quand je le saisis, alors la même page montre le nom du groupe et me demande si je montre mon nom, sans réponse cochée d'avance ; avec un code périmé, le nom du groupe n'est pas montré. (CA-67, CA-81)
- [x] AC5 — Étant donné un membre qui montrait son nom, quand il change d'avis, alors les responsables ne voient plus que son pseudonyme. (CA-67)
- [x] AC6 — Étant donné tous les écrans et toutes les réponses de l'API, quand je regarde un autre utilisateur, alors je ne vois que son pseudonyme, sauf une adresse que j'ai saisie et le nom qu'un membre montre aux responsables de son groupe. (CA-39)

#### Dependencies
s20-create-group

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Inviter par un lien ou un code », « Entrer dans la classe »

### Story s23-class-tracking — Suivre la progression de la classe

Source: `docs/prd.md`, CA-76, CA-77, CA-78, CA-79, CA-103
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je déclare que j'enseigne à un groupe et je vois où en est chaque élève, semaine par semaine. Les élèves le savent et peuvent arrêter le partage. Je ne vois jamais leurs notes.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné un groupe dont je suis propriétaire, quand je n'ai pas déclaré y enseigner, alors je ne vois aucun suivi ; quand je le déclare, alors les membres sont prévenus et je vois la progression de ceux qui n'ont pas arrêté le partage ; un modérateur ne voit jamais rien, API comprise. (CA-76)
- [x] AC2 — Étant donné un groupe suivi, quand j'y entre, alors la page dit que ma progression sera visible, et de qui ; quand j'arrête le partage, alors l'enseignant ne voit plus rien de moi, API comprise ; quand je le reprends, alors elle redevient visible. (CA-77)
- [x] AC3 — Étant donné une invitation non acceptée, quand l'enseignant ouvre le suivi, alors il ne voit rien de la progression de cette personne, API comprise. (CA-83)
- [x] AC4 — Étant donné le suivi, quand je filtre sur « a » puis sur « moins de 50 % acquis », alors les deux filtres se combinent et la progression d'ensemble ne porte que sur les élèves affichés. (CA-78)
- [x] AC5 — Étant donné un élève, quand j'ouvre son évolution, alors je vois ses cartes nouvelles, fragiles et acquises semaine par semaine, et rien d'avant son entrée dans le groupe. (CA-103)
- [x] AC6 — Étant donné le suivi et ses réponses d'API, quand je les lis, alors je n'y trouve ni note, ni deck qui n'est pas partagé avec le groupe. (CA-79, CA-103)
- [x] AC7 — Étant donné les réglages de notifications, quand je cherche l'activation d'un suivi de classe, alors elle est activée, bloquée et expliquée. (CA-23)

#### Dependencies
s21-share-with-group et s22-join-group-by-code

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Suivre sa classe », « Entrer dans la classe »

## V4 · Ouvrir au public

### Story s24-public-catalog — Publier un deck et le trouver au catalogue

Source: `docs/prd.md`, CA-25, CA-73, CA-80, CA-105
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je publie un deck avec des étiquettes publiques. Toute personne connectée le trouve, le révise et le copie. Je peux le repasser en privé.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné un deck que je publie, quand une personne connectée ouvre le catalogue, alors elle le trouve, l'ajoute à ses révisions et le copie ; sans cet ajout, il n'entre pas dans ses révisions. (CA-13, CA-25)
- [x] AC2 — Étant donné un deck public, quand je le repasse en privé, alors il quitte le catalogue et les copies restent ; en différé, ceux qui l'avaient ajouté y ont accès jusqu'à la date annoncée ; en immédiat, ils ne l'ont plus. (CA-25)
- [x] AC3 — Étant donné un deck publié avec « Maths » et « 2nde », quand on filtre le catalogue sur ces deux étiquettes, alors on le trouve ; quand quelqu'un tape « maths », alors l'app propose « Maths », et c'est la même étiquette. Elles ne donnent aucun droit, et mes étiquettes personnelles restent invisibles. (CA-73)
- [x] AC4 — Étant donné un deck publié sans étiquette publique ni langue, quand je cherche son nom, alors je le trouve. (CA-80)
- [x] AC5 — Étant donné un fichier qui porte des étiquettes publiques, quand je l'importe, alors le deck reste privé et seuls ceux qui en ont la gestion voient ces étiquettes, API comprise ; quand je le publie, alors elles me sont proposées. (CA-105)
- [x] AC6 — Étant donné une session sans compte, quand j'ouvre le catalogue, alors l'accès est refusé, API comprise. (CA-54)

#### Dependencies
s06-tags, s12-delegate-rights, s14-share-card-copy-deck et s15-notifications

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Publier, trouver, copier », « Repasser un deck en privé »

### Story s25-report-moderate — Signaler et modérer un deck public

Source: `docs/prd.md`, CA-50, CA-51, CA-97, CA-98
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je signale un deck public et je suis ma demande. Un administrateur le retire du catalogue avec un motif, que le créateur peut contester une fois sans savoir qui a signalé.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné un deck que j'ai signalé, quand un administrateur le retire du catalogue, alors son créateur reçoit le motif et ne peut pas le republier sans l'accord d'un administrateur. (CA-50)
- [x] AC2 — Étant donné mon signalement, quand le créateur du deck cherche qui l'a fait ou ce que j'ai écrit, alors il ne trouve rien, API comprise. (CA-50, CA-51)
- [x] AC3 — Étant donné « Mes signalements », quand j'ouvre le mien, alors je vois mon texte, son état et la décision ; quand j'ajoute un commentaire, alors l'administrateur le voit. (CA-51)
- [x] AC4 — Étant donné un deck retiré, quand je conteste, alors un message part ; une seconde contestation du même retrait est refusée, API comprise. (CA-97)
- [x] AC5 — Étant donné un compte qui n'administre pas l'instance, quand il veut voir les signalements des autres ou retirer un deck, alors c'est refusé, API comprise. (CA-98)
- [x] AC6 — Étant donné les réglages de notifications, quand je cherche le retrait du catalogue, alors il est activé, bloqué et expliqué. (CA-23)

#### Dependencies
s24-public-catalog

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Signaler un deck et suivre son signalement », « Traiter un signalement et contester »

### Story s26-import-anki — Importer un deck Anki

Source: `docs/prd.md`, CA-28, CA-54
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je choisis un fichier `.apkg`, avec ou sans compte. Je retrouve mes cartes dans des decks, et un rapport dit ce qui n'a pas été repris, comme les images et les sons.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné un fichier `.apkg` avec des sous-decks, quand je l'importe, alors ses cartes arrivent dans de nouveaux decks, un par sous-deck, et le rapport liste ce qui n'est pas repris, images et sons compris. (CA-28)
- [x] AC2 — Étant donné le même deck exporté dans le format actuel d'Anki et dans l'ancien, quand j'importe les deux, alors le résultat est le même. (CA-28)
- [x] AC3 — Étant donné une carte à trous d'Anki avec un complément, quand je l'importe, alors le complément est conservé. (CA-02)
- [x] AC4 — Étant donné une session sans compte, quand j'importe un deck Anki, alors ses cartes arrivent sans images ni sons et le fichier n'est pas gardé ; ajouter une image à une carte est refusé. (CA-54)

#### Dependencies
s03-import-csv-markdown, s05-cloze-and-two-way-cards et s10-google-sign-in

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Importer un deck Anki »

### Story s27-export-data — Exporter ses données ou un deck

Source: `docs/prd.md`, CA-02, CA-52, CA-53
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je télécharge toutes mes données dans un fichier, ou un seul deck au format d'Anki. Je peux donc partir avec mon travail.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [ ] AC1 — Étant donné mon compte, quand j'exporte mes données, alors le fichier contient mes decks, mes cartes, mes étiquettes et ma progression. (CA-52)
- [x] AC2 — Étant donné ce fichier, quand je le lis, alors je n'y trouve aucune donnée personnelle d'une autre personne. (CA-39, CA-52)
- [x] AC3 — Étant donné un deck exporté en `.apkg`, quand je l'ouvre dans Anki, alors toutes ses cartes y sont. À essayer dans le vrai Anki. (CA-53)
- [x] AC4 — Étant donné une carte à trous avec un complément, quand je l'exporte vers Anki, alors le complément est conservé. (CA-02)

#### Dependencies
s05-cloze-and-two-way-cards, s06-tags et s26-import-anki

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Exporter ses données ou un deck »

### Story s28-transfer-deck — Transmettre un deck

Source: `docs/prd.md`, CA-38
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je veux confier pour de bon un deck, une carte ou un dossier à quelqu'un. Je lui propose le rôle de créateur, et je le garde tant que personne n'a accepté.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné un deck, une carte ou un label dont je suis le créateur, quand quelqu'un veut me retirer ce rôle, alors c'est refusé, API comprise. (CA-38)
- [x] AC2 — Étant donné une proposition de transmission, quand la personne accepte, alors elle devient créateur ; tant que personne n'a accepté, je garde le rôle et je peux annuler. (CA-38)
- [x] AC3 — Étant donné un refus, ou un délai dépassé, quand l'app m'indique la personne préconisée et que je ne réponds pas à temps, alors le rôle lui est proposé automatiquement. (CA-38)
- [x] AC4 — Étant donné les réglages de notifications, quand je cherche la transmission du rôle de créateur, alors elle est activée, bloquée et expliquée. (CA-23)

#### Dependencies
s12-delegate-rights, s15-notifications et s17-share-folder

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Transmettre le rôle de créateur »

### Story s29-delete-account — Supprimer son compte

Source: `docs/prd.md`, CA-55, CA-56, CA-85, CA-86, CA-87, CA-88
Delivered: [PR 20](https://github.com/FlorianCcj/learning-app/pull/20), dans `dev` le 2026-12-21

**Parcours.** Je supprime mon compte, avec un délai pour changer d'avis. Ensuite mes données sont effacées, et ce que d'autres utilisent est proposé à une personne après l'autre.

#### Complexity
— (non notée à l'époque)

#### Acceptance criteria
- [x] AC1 — Étant donné un compte supprimé, quand je me reconnecte avant la fin du délai et que j'annule, alors mes decks, mes droits et ma progression sont intacts. (CA-55)
- [x] AC2 — Étant donné un compte supprimé, quand le délai passe, alors ma progression et mes données personnelles sont effacées, et les copies de mes decks faites par d'autres restent. (CA-56)
- [ ] AC3 — Étant donné un deck dont j'étais le créateur, quand mon compte est effacé, alors le rôle est proposé au propriétaire que j'ai désigné, sinon au plus ancien propriétaire, sinon à l'utilisateur qui y a accès depuis le plus longtemps, hors lecture publique. (CA-85)
- [ ] AC4 — Étant donné un label dont j'étais le créateur, quand mon compte est effacé, alors il est proposé au propriétaire que j'ai désigné, sinon au plus ancien propriétaire, puis modérateur, gestionnaire, éditeur, lecteur. (CA-87)
- [x] AC5 — Étant donné une succession en cours, quand la personne refuse ou ne répond pas à temps, alors le rôle est proposé à la suivante ; en attendant, l'objet garde ses propriétaires et ses droits, et personne ne peut le supprimer. (CA-86)
- [x] AC6 — Étant donné un deck ou un label auquel personne d'autre n'a accès, quand mon compte est effacé, alors il est effacé ; les cartes que j'ai créées dans un deck passent au créateur de ce deck, ou sont effacées avec lui. (CA-88)

#### Dependencies
s20-create-group et s28-transfer-deck

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Supprimer son compte »

## Reste à faire

Règles de `docs/prd.md` déjà décidées, mais pas encore codées. La liste vient d'une relecture du PRD contre le code, règle par règle (`docs/reviews/stories.md`). Chaque critère cite son CA-xx, ou sa décision quand aucun CA ne le couvre.

Les stories sont dans l'ordre où elles peuvent se faire. Les défauts de stories livrées se corrigent à part, par `/ztp-flow ticket:<n°>` :

| Issue | Défaut | Bloque |
|---|---|---|
| [58](https://github.com/FlorianCcj/learning-app/issues/58) | Un groupe est effacé avec le compte de son créateur, au lieu d'être proposé à la personne suivante | s34, s38 |
| [59](https://github.com/FlorianCcj/learning-app/issues/59) | Perdre un accès par un groupe ou un dossier n'est pas annoncé | — |
| [60](https://github.com/FlorianCcj/learning-app/issues/60) | L'export Anki oublie des étiquettes et des dossiers que je vois | — |
| [61](https://github.com/FlorianCcj/learning-app/issues/61) | L'export de mes données oublie les decks dont je suis propriétaire, et ne dit pas ce qui manque | — |
| [62](https://github.com/FlorianCcj/learning-app/issues/62) | Partager un dossier avec un groupe ne demande pas de confirmer | — |
| [63](https://github.com/FlorianCcj/learning-app/issues/63) | La succession ne compte pas l'ancienneté d'un accès reçu par un dossier ou un groupe | — |
| [64](https://github.com/FlorianCcj/learning-app/issues/64) | « Bachoter » et « Réviser quand même » ne sont pas proposés partout | — |

### Story s31-tracking-filters — Filtrer le suivi par dernière révision et par dossier

Source: `docs/prd.md`, « Labels : tri personnel, dossiers et groupes » (filtres du suivi) ; D-108, D-153

**Parcours.** J'enseigne à un groupe. Je cherche les élèves qui ne révisent plus, ou je ne regarde que les decks d'un dossier. Les lignes et l'ensemble se recalculent.

#### Complexity
3

#### Acceptance criteria
- [ ] AC1 — Étant donné un élève qui a révisé il y a 10 jours et un autre hier, quand je filtre sur « pas révisé depuis 7 jours », alors seul le premier reste, et la progression d'ensemble ne porte que sur lui. (CA-78, D-153)
- [ ] AC2 — Étant donné un élève qui a révisé il y a 20 jours, quand je filtre sur 14 jours, alors il reste affiché ; quand je filtre sur 30 jours, alors il ne l'est plus. (D-153)
- [ ] AC3 — Étant donné un élève qui n'a jamais révisé les decks du groupe, quand je filtre sur « pas révisé depuis 30 jours », alors il reste affiché. (D-153)
- [ ] AC4 — Étant donné un dossier partagé avec le groupe, quand je le choisis seul, alors chaque ligne et la progression d'ensemble ne comptent que ses decks. (D-153)
- [ ] AC5 — Étant donné un deck partagé avec le groupe, quand je le choisis seul, alors chaque ligne et la progression d'ensemble ne comptent que lui. (D-153)
- [ ] AC6 — Étant donné un dossier choisi, quand j'ajoute « moins de 50 % acquis » ou « pas révisé depuis 7 jours », alors la part acquise et la date ne portent que sur ses decks. (CA-78, D-153)
- [ ] AC7 — Étant donné un deck ou un dossier qui n'est pas partagé avec le groupe, quand je demande le suivi dessus, alors c'est refusé, API comprise, et la liste proposée ne le montre pas. (CA-79)
- [ ] AC8 — Étant donné un élève qui a arrêté le partage, quand j'utilise un de ces filtres, alors il n'apparaît pas, et rien ne dit quand il a révisé, API comprise. (CA-77)
- [ ] AC9 — Étant donné un deck et un dossier demandés ensemble, quand l'API reçoit la demande, alors elle la refuse ; l'écran n'a qu'un seul champ pour les deux. (D-153)

#### Dependencies
s23-class-tracking

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Suivre sa classe » (filtre « Dernière révision ▾ », dossier « 2nde ▾ »)
- Code : `api/src/learning_app_api/services/class_tracking.py` (`Filters`, `_kept`, `_line`, `_sum`), `routes/class_tracking.py`, `store/class_tracking.py` (`group_decks` connaît déjà les dossiers donnés au groupe), `web/app/groups/[id]/tracking/tracking-filters.tsx` et `page.tsx`. Pas de migration.
- La dernière révision est déjà calculée et affichée, par deck et par élève (`last_review`).
- **Piège :** le filtre par deck livré ne fait que cacher des élèves ; seul, il ne change ni les lignes ni le total. AC5 change donc un comportement existant, et ses tests.
- Les filtres ne touchent pas l'évolution semaine par semaine d'un élève, qui porte toujours sur tous les decks du groupe (D-139).
- Un deck peut être dans un dossier **et** donné directement au groupe : il ne compte qu'une fois.
- Contrat d'API : parcours complet.

### Story s32-transfer-deadline — Régler le délai pour accepter le rôle de créateur

Source: `docs/prd.md`, « Partage et droits » (transmission du rôle) ; D-67, D-154

**Parcours.** Dans les réglages de mon deck, de mon étiquette ou de mon dossier, je choisis combien de jours une personne a pour accepter le rôle de créateur. Sans réglage, le délai de l'instance s'applique.

#### Complexity
3

#### Acceptance criteria
- [ ] AC1 — Étant donné un deck réglé à 10 jours par son créateur ou un propriétaire, quand le créateur propose le rôle, alors la demande affiche une date limite dans 10 jours. (CA-38)
- [ ] AC2 — Étant donné une étiquette ou un dossier réglé à 10 jours, quand le créateur propose le rôle, alors la date limite est dans 10 jours. (CA-38)
- [ ] AC3 — Étant donné un deck sans délai réglé, quand le rôle est proposé, alors le délai de l'instance s'applique, et les réglages l'affichent. (D-67)
- [ ] AC4 — Étant donné une carte d'un deck réglé à 10 jours, quand son créateur en propose le rôle, alors la date limite est dans 10 jours. (D-67)
- [ ] AC5 — Étant donné un droit de gestion, d'édition ou de lecture, quand je veux changer le délai, alors c'est refusé, API comprise. (D-67)
- [ ] AC6 — Étant donné un dossier réglé à 10 jours, quand le compte de son créateur est effacé et que la succession commence, alors chaque personne a 10 jours pour répondre. (D-67, D-80)
- [ ] AC7 — Étant donné une demande déjà envoyée, quand le délai change, alors sa date limite ne change pas ; la demande suivante prend le nouveau délai. (D-154)
- [ ] AC8 — Étant donné un délai de 0 jour, ou au-delà du maximum de l'instance, quand je l'enregistre, alors il est refusé avec la limite. (D-154)

#### Dependencies
s28-transfer-deck et s29-delete-account

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Transmettre le rôle de créateur ». Le panneau actuel (`web/components/access/transfer-panel.tsx`) n'est montré qu'au créateur : un propriétaire doit pouvoir atteindre le réglage.
- Code : `services/transfers.py` lit `transfer_accept_days` à deux endroits, `_ask` et `offer_in_succession` ; les deux doivent suivre le réglage de l'objet. Aussi `store/tables.py` (`Deck`, `Label`), les routes et le contrat.
- Migration : une colonne par table, vide par défaut, compatible avec la version précédente (D-145).
- Le maximum est une variable d'environnement, 365 jours par défaut, dans `config.py`, `.env.example` et `docker-compose.yml`.
- Les groupes sont dans s38 : leur rôle de créateur ne se transmet pas encore.
- `TRANSFER_CREATOR_REPLY_DAYS`, le délai de réponse du créateur, reste un réglage de l'instance (D-67).
- Migration et contrat d'API : parcours complet.

### Story s33-show-account-being-deleted — Voir sur un deck ou un dossier qu'un compte est en cours de suppression

Source: `docs/prd.md`, « Suppression de compte » ; D-80

**Parcours.** Une personne avec qui je partage des decks a supprimé son compte et peut encore changer d'avis. Sur nos decks et nos dossiers, je vois son pseudonyme barré, avec « suppression en cours ». Rien d'autre ne change pour moi.

#### Complexity
3

#### Acceptance criteria
- [ ] AC1 — Étant donné un deck, une carte ou un dossier partagé, quand j'ouvre ses accès pendant le délai d'annulation, alors le pseudonyme de cette personne est barré, avec « suppression en cours », et mes droits n'ont pas changé. (D-80)
- [ ] AC2 — Étant donné un deck créé par cette personne, quand j'ouvre mes decks, la page du deck ou le catalogue, alors son pseudonyme est montré de la même façon. (D-80)
- [ ] AC3 — Étant donné un dossier créé par cette personne, ou un deck qu'elle a rangé dans un dossier, quand j'ouvre mes dossiers ou ce dossier, alors son pseudonyme est montré de la même façon. (D-80)
- [ ] AC4 — Étant donné un lecteur d'écran, quand il lit ce pseudonyme, alors il lit aussi « suppression en cours », en français comme en anglais. (D-80)
- [ ] AC5 — Étant donné cette personne, quand elle annule la suppression, alors son pseudonyme redevient normal sur tous ces écrans. (CA-55)
- [ ] AC6 — Étant donné une réponse de l'API qui la nomme, quand je la lis, alors je n'y trouve que son pseudonyme et cet état : ni date d'effacement, ni nom, ni e-mail. (CA-39, D-80)
- [ ] AC7 — Étant donné une personne sans compte qui lit le deck par un lien de lecture, quand elle l'ouvre, alors rien ne lui dit que ce compte est en cours de suppression, API comprise. (D-97)

#### Dependencies
s24-public-catalog et s29-delete-account

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Supprimer son compte » (écran « Accès », pseudonyme barré)
- **À poser ici, réutilisé par s35 et s34 :** une seule source pour l'état dans l'API, et un seul composant du site pour afficher une personne.
- Code : `pseudonyms()` dans `store/access.py`, puis `services/sharing.py` (`_entries`), `services/decks.py` (`summaries`), `services/folders.py`, `services/labels.py`. `store/catalog.py` lit `User.pseudonym` directement, sans passer par `pseudonyms()`.
- L'état est la ligne `AccountDeletion` de la personne. Pas de migration attendue.
- Contrat d'API : parcours complet.

### Story s35-show-deletion-elsewhere — Voir la même chose dans les groupes, les notifications et le reste

Source: `docs/prd.md`, « Suppression de compte » ; D-80, D-157

**Parcours.** La personne dont le compte est en cours de suppression apparaît aussi dans mes groupes, mes notifications et mes demandes. Je la vois partout de la même façon.

#### Complexity
4

#### Acceptance criteria
- [ ] AC1 — Étant donné un groupe dont cette personne est créateur, modérateur ou membre, quand j'ouvre le groupe, alors son pseudonyme est barré, avec « suppression en cours ». (D-80)
- [ ] AC2 — Étant donné une invitation reçue d'elle, ou sa demande d'entrer dans mon groupe, quand je l'ouvre, alors elle est montrée de la même façon. (D-80)
- [ ] AC3 — Étant donné le suivi de classe, quand j'ouvre la liste des élèves, ou quand je lis qui voit ma progression, alors elle est montrée de la même façon. (D-80)
- [ ] AC4 — Étant donné une notification ou un signalement d'erreur dans une carte qui vient d'elle, quand je l'ouvre, alors elle est montrée de la même façon. (D-80)
- [ ] AC5 — Étant donné un deck en suppression où elle a ajouté des cartes, une carte qu'elle a suspendue pour tous, ou une carte partagée seule qu'elle a créée, quand je les ouvre, alors elle est montrée de la même façon. (D-80)
- [ ] AC6 — Étant donné une demande de transmission envoyée par elle avant de supprimer son compte, quand je l'ouvre, alors elle est montrée de la même façon ; quand je veux accepter pendant le délai, alors c'est refusé, API comprise, car la demande est gelée. (D-80, D-157)
- [ ] AC7 — Étant donné une demande à qui il restait 5 jours, quand la suppression est annulée 10 jours plus tard, alors personne d'autre n'a été sollicité, et il reste 5 jours pour accepter. (D-157)
- [ ] AC8 — Étant donné cette personne, quand elle annule la suppression, alors son pseudonyme redevient normal sur tous ces écrans. (CA-55)
- [ ] AC9 — Étant donné une de ces réponses de l'API, quand je la lis, alors je n'y trouve que son pseudonyme et cet état. (CA-39, D-80)

#### Dependencies
s15-notifications, s20-create-group, s22-join-group-by-code, s23-class-tracking, s28-transfer-deck et s33-show-account-being-deleted

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Supprimer son compte », « Gérer un groupe », « Suivre sa classe »
- **Second risque :** le gel d'une demande (AC6, AC7) est une règle, pas un affichage. Elle manque dans le code livré. Le plan la traite en premier, avec ses propres tests ; si le plan dépasse une dizaine de tâches, elle devient une story à part.
- **À confirmer au plan :** refuser une demande gelée, et le délai de réponse du créateur quand une personne préconisée lui est déjà indiquée. Choix proposé : on peut refuser, et tous les délais s'arrêtent.
- **Risque :** en oublier un. La liste, dans `api/src/learning_app_api/services/` : `groups.py` (créateur, membres, invitations), `group_links.py` (demandes d'entrée), `class_tracking.py` (lignes, enseignants), `notifications.py`, `card_errors.py`, `transfers.py` (demandes, personne proposée), `trash.py`, `shared_cards.py`, `decks.py` (« suspendue par »), `reports.py` (auteurs de signalements, pour l'administration seule). La refaire au plan avec `grep -rn "pseudonym"`.
- `groups.py`, `group_links.py`, `class_tracking.py`, `transfers.py` et `reports.py` lisent `User.pseudonym` directement.
- AC6 et AC7 : dans `services/transfers.py`, ni `answer` ni `advance_transfers` ne regardent si le créateur est en cours de suppression. L'heure du gel est celle de la suppression (`AccountDeletion.asked_at`).
- Le créateur d'un deck ne doit rien apprendre sur qui l'a signalé (D-73), sauf s'il est administrateur (D-162).
- Réutiliser la source et le composant de s33. Pas de migration attendue.
- Contrat d'API : parcours complet.

### Story s34-show-succession — Voir qu'un objet attend un nouveau créateur

Source: `docs/prd.md`, « Suppression de compte » ; D-80

**Parcours.** Le créateur d'un deck partagé est parti pour de bon. Je vois « compte supprimé » à sa place et « succession en cours » sur le deck, jusqu'à ce que quelqu'un reprenne le rôle.

#### Complexity
3

#### Acceptance criteria
- [ ] AC1 — Étant donné un deck dont le compte du créateur est effacé, quand j'ouvre ses accès, alors je vois « compte supprimé » à la place du pseudonyme, avec « succession en cours ». (D-80)
- [ ] AC2 — Étant donné ce même deck, quand j'ouvre mes decks ou sa page, alors il reste parmi les decks des autres, avec les deux mentions, et aucune action réservée au créateur ne m'est proposée. (D-80)
- [ ] AC3 — Étant donné ce même deck s'il est public, ou une de ses cartes partagée seule, quand j'ouvre le catalogue ou « Cartes partagées avec moi », alors je vois les deux mentions. (D-80)
- [ ] AC4 — Étant donné un dossier ou un groupe dont le compte du créateur est effacé, quand je l'ouvre, alors je vois les deux mentions. (D-80)
- [ ] AC5 — Étant donné une succession en cours, quand quelqu'un accepte le rôle, alors les deux mentions disparaissent et son pseudonyme est affiché. (D-80)
- [ ] AC6 — Étant donné une notification, ou une carte suspendue pour tous, qui vient d'un compte effacé, quand je la lis, alors je vois « compte supprimé », sans « succession en cours ». (D-80)
- [ ] AC7 — Étant donné une réponse de l'API sur cet objet, quand je la lis, alors je n'y trouve ni l'ancien pseudonyme, ni le nom, ni l'e-mail, ni à qui le rôle est proposé. (CA-39, D-80)

#### Dependencies
s33-show-account-being-deleted, s35-show-deletion-elsewhere et l'issue 58 (pour les groupes, AC4)

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Supprimer son compte » (écran « Accès », « Compte supprimé »)
- **Piège vérifié :** dans les réponses des decks, `creator: null` veut dire « c'est moi ». Un compte effacé n'a plus de pseudonyme : son deck arrive aussi avec `creator: null`, et l'écran le range dans mes decks (`services/decks.py`, `summaries` ; `web/app/decks/page.tsx` ; `web/app/decks/[id]/page.tsx`). Même code pour les dossiers et les étiquettes (`services/folders.py`, `services/labels.py`). L'API refuse bien ce qui est réservé au créateur ; seul l'affichage se trompe.
- L'état « succession en cours » est la ligne `Transfer` de l'objet avec `succession`. Un compte effacé est un `User` de type supprimé, sans pseudonyme (`make_tombstone`). Pas de migration attendue.
- Après l'effacement, une notification perd son auteur (`actor_id` vidé) : distinguer « compte supprimé » d'une notification qui n'a jamais eu d'auteur.
- Contrat d'API : parcours complet.

### Story s36-group-owners — Avoir plusieurs propriétaires dans un groupe

Source: `docs/prd.md`, « Labels : tri personnel, dossiers et groupes » (propriétaires d'un groupe) ; D-21, D-39, D-108, D-156

**Parcours.** Nous sommes deux à enseigner à la même classe. Je nomme ma collègue propriétaire du groupe : elle le gère et suit la classe comme moi.

#### Complexity
4

#### Acceptance criteria
- [ ] AC1 — Étant donné un membre de mon groupe, quand je le nomme propriétaire, alors il renomme le groupe, invite et retire des membres, et nomme des modérateurs et des propriétaires. (D-21, D-39)
- [ ] AC2 — Étant donné un propriétaire, quand il partage un deck qu'il gère avec le groupe, ou retire son rôle à un autre propriétaire, alors c'est accepté. (D-21, D-68)
- [ ] AC3 — Étant donné deux propriétaires, quand un seul déclare enseigner au groupe, alors lui seul voit le suivi, API comprise. (CA-76)
- [ ] AC4 — Étant donné un propriétaire qui n'est pas le créateur, quand il veut supprimer le groupe ou retirer son rôle au créateur, alors c'est refusé, API comprise. (CA-38)
- [ ] AC5 — Étant donné un modérateur ou un membre, quand il veut nommer ou retirer un propriétaire, alors c'est refusé, API comprise. (CA-47, D-39)
- [ ] AC6 — Étant donné un propriétaire à qui on retire ce rôle, quand il rouvre le groupe, alors il en est simple membre, il ne voit plus le suivi, et sa déclaration d'enseignement est effacée. (D-108)
- [ ] AC7 — Étant donné un membre qui a choisi de montrer son nom aux responsables, quand un nouveau propriétaire ouvre le groupe, alors il le voit ; il ne voit pas celui des autres. (D-66, D-96)
- [ ] AC8 — Étant donné un propriétaire qui enseigne au groupe, quand il le quitte ou en est retiré, puis y revient, alors il est simple membre et ne voit pas le suivi, API comprise. (CA-76, D-108)
- [ ] AC9 — Étant donné une personne qui n'est pas membre du groupe, quand je veux la nommer propriétaire, alors c'est refusé, API comprise ; un membre, lui, le devient sans nouvel accord. (D-156)

#### Dependencies
s20-create-group, s22-join-group-by-code et s23-class-tracking

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Gérer un groupe », « Nommer un modérateur » (même geste, un choix de plus)
- **Risque :** le code confond « propriétaire » et « créateur » : `role_of` et `_owned` (`services/groups.py`), `_taught` et les enseignants (`services/class_tracking.py`), `share_with_group` (`services/sharing.py`), `services/group_links.py`. Un endroit oublié donne trop de droits ou pas assez : un test de refus par droit.
- Aujourd'hui le créateur n'est pas membre (`Membership`). Un propriétaire nommé l'est. Ce qu'il voit de sa propre progression ne change pas.
- La déclaration d'enseignement est gardée à part de l'appartenance : `leave_group` et `remove_member` n'y touchent pas aujourd'hui (AC8).
- Migration : un rôle sur `Membership` et la date où il est obtenu, compatible avec la version précédente (D-145). Cette date donne l'ancienneté (D-38), dont s38 a besoin.
- Un propriétaire nommé peut quitter le groupe, comme tout membre. **À confirmer au plan :** il n'apparaît plus comme élève dans le suivi, comme le créateur aujourd'hui.
- Droits, migration et contrat d'API : parcours complet.

### Story s37-name-moderators — Laisser un modérateur en nommer d'autres

Source: `docs/prd.md`, « Labels : tri personnel, dossiers et groupes » (modération) ; D-44

**Parcours.** Je modère un groupe. Je nomme un autre modérateur pour m'aider, et je peux lui retirer ce rôle.

#### Complexity
2

#### Acceptance criteria
- [ ] AC1 — Étant donné un modérateur, quand il nomme un membre modérateur, alors ce membre invite et retire des membres. (CA-46, D-44)
- [ ] AC2 — Étant donné un modérateur, quand il retire la modération à une personne qu'il a nommée, alors elle redevient simple membre. (D-44)
- [ ] AC3 — Étant donné un modérateur, quand il veut la retirer à une personne nommée par quelqu'un d'autre, ou la retirer du groupe, alors c'est refusé, API comprise. (D-44)
- [ ] AC4 — Étant donné un propriétaire, quand il retire la modération à n'importe qui, alors c'est accepté. (D-44)
- [ ] AC5 — Étant donné un simple membre, quand il veut nommer un modérateur, alors c'est refusé, API comprise. (CA-47)

#### Dependencies
s36-group-owners

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Nommer un modérateur »
- Code : `set_moderator` et `remove_member` (`services/groups.py`), réservé aujourd'hui au propriétaire.
- Migration : garder qui a nommé chaque modérateur, et quand. Pour ceux qui existent déjà, l'auteur reste vide (seul un propriétaire peut alors les retirer) et la date est celle de leur entrée dans le groupe.
- Si le modérateur qui a nommé part ou perd son rôle, ceux qu'il a nommés restent ; un propriétaire s'en charge.
- Droits, migration et contrat d'API : parcours complet, malgré la complexité (`AGENTS.md`).

### Story s38-transfer-group — Transmettre un groupe

Source: `docs/prd.md`, « Partage et droits » et « Labels » (créateur d'un groupe) ; D-21, D-38, D-67, D-155

**Parcours.** Je change d'école et je confie mon groupe pour de bon. Je propose le rôle de créateur, et je le garde tant que personne n'a accepté.

#### Complexity
3

#### Acceptance criteria
- [ ] AC1 — Étant donné un groupe dont je suis le créateur, quand la personne à qui je propose le rôle accepte, qu'elle soit membre du groupe ou non, alors elle en devient créateur et j'en reste propriétaire. (CA-38, D-155)
- [ ] AC2 — Étant donné une proposition en attente, quand j'annule ou que la personne refuse, alors je garde le rôle. (CA-38)
- [ ] AC3 — Étant donné un refus ou un délai dépassé, quand l'app m'indique la personne préconisée, alors c'est le plus ancien propriétaire, sinon le plus ancien modérateur, sinon le plus ancien membre. (CA-38, D-155)
- [ ] AC4 — Étant donné un groupe réglé à 10 jours par son créateur ou un propriétaire, quand le rôle est proposé, par transmission ou par succession, alors la date limite est dans 10 jours. (CA-38, D-67)
- [ ] AC5 — Étant donné un propriétaire, un modérateur ou un membre, quand il veut proposer le rôle de créateur, alors c'est refusé, API comprise. (CA-38)
- [ ] AC6 — Étant donné un modérateur ou un membre, quand il veut changer le délai, alors c'est refusé, API comprise. (D-67)
- [ ] AC7 — Étant donné une personne qui a déjà créé un groupe du même nom, quand elle accepte, alors elle doit d'abord choisir un autre nom pour l'un des deux ; rien n'est transmis avant. (D-155)
- [ ] AC8 — Étant donné une personne extérieure au groupe, quand elle n'a pas encore accepté, alors elle n'en voit que le nom et qui le propose, API comprise. (D-116, D-155)
- [ ] AC9 — Étant donné une transmission acceptée, quand le nouveau créateur ouvre le groupe, alors il ne voit pas le suivi tant qu'il n'a pas déclaré enseigner. (CA-76, D-155)
- [ ] AC10 — Étant donné l'ancien créateur, devenu membre et propriétaire, quand un responsable ouvre le groupe, alors seul son pseudonyme est montré tant qu'il n'a pas choisi de montrer son nom. (CA-67)

#### Dependencies
s28-transfer-deck, s32-transfer-deadline, s36-group-owners et l'issue 58

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Transmettre le rôle de créateur », « Gérer un groupe »
- Code : `services/transfers.py`. `_mine` passe par `reached`, qui ne connaît que les étiquettes et les dossiers (`reached_label`) : un groupe y est introuvable. `web/components/access/transfer-panel.tsx` est à placer dans la page du groupe.
- La personne qui accepte n'est plus membre ; l'ancien créateur devient membre et propriétaire. Les accès donnés au groupe ne changent pas.
- L'ordre de succession d'un groupe vient de l'issue 58 ; ne pas en écrire un second.
- Le nom d'un groupe est unique par créateur (`group_name_taken`). AC7 vaut aussi pour une succession.
- Droits et contrat d'API : parcours complet.

### Story s39-anki-preview — Voir un deck Anki avant de l'importer

Source: `docs/prd.md`, « Import » ; D-74

**Parcours.** Je choisis un fichier `.apkg`. Je vois les decks qu'il contient, leurs premières cartes et ce qui ne sera pas repris. Je change un nom si je veux, puis je confirme.

#### Complexity
4

#### Acceptance criteria
- [ ] AC1 — Étant donné un fichier `.apkg` avec deux sous-decks, quand je l'envoie, alors je vois pour chacun son nom, son nombre de cartes et ses premières cartes, et rien n'est encore créé. (D-74)
- [ ] AC2 — Étant donné cet aperçu, quand le fichier contient des images, des sons ou des notes non reprises, alors je les vois avec la raison avant de confirmer. (D-74)
- [ ] AC3 — Étant donné cet aperçu, quand je change le nom proposé d'un deck et que je confirme, alors le deck est créé sous ce nom. (D-74)
- [ ] AC4 — Étant donné cet aperçu, quand je renonce ou que je ne confirme pas à temps, alors aucun deck n'est créé et le contenu lu est effacé. (D-74, D-125)
- [ ] AC5 — Étant donné un import confirmé deux fois, quand j'ouvre mes decks, alors il n'a été fait qu'une fois. (D-74)
- [ ] AC6 — Étant donné l'aperçu d'une autre personne, quand je veux l'ouvrir ou le confirmer, alors il est introuvable, API comprise. (D-125)
- [ ] AC7 — Étant donné une session sans compte, quand j'importe un deck Anki, alors j'ai le même aperçu et le fichier n'est pas gardé. (CA-54)

#### Dependencies
s26-import-anki

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Importer un deck Anki », et l'aperçu de « Importer un fichier CSV »
- Le chemin existe pour CSV et Markdown : `ImportDraft`, `preview_import`, `confirm_import`, `delete_old_drafts` (`services/imports.py`), `web/app/import/import-preview.tsx`. À étendre, pas à doubler.
- **Risque :** la taille. Un paquet Anki peut contenir bien plus de cartes qu'un CSV, et son contenu lu attend la confirmation en base (Turso). Mesurer au plan avec `import_max_cards` cartes ; sinon, renvoyer le fichier à la confirmation.
- Les limites de temps, de mémoire et de nombre de cartes de `import_anki` valent dès l'aperçu ; la place restante se vérifie à la confirmation.
- Contrat d'API : parcours complet.

### Story s40-anki-destination — Choisir où va chaque sous-deck Anki

Source: `docs/prd.md`, « Import » ; D-74, D-76

**Parcours.** J'ai déjà un deck « Japonais ». Pour chaque sous-deck du fichier, je choisis un nouveau deck ou un deck que je peux modifier. Les cartes déjà là ne sont pas ajoutées en double.

#### Complexity
3

#### Acceptance criteria
- [ ] AC1 — Étant donné un fichier avec deux sous-decks, quand j'en envoie un dans un nouveau deck et l'autre dans « Japonais », alors les cartes arrivent là où je l'ai choisi. (D-74)
- [ ] AC2 — Étant donné un deck que je peux seulement lire, quand je veux y importer, alors c'est refusé, API comprise, et rien n'est créé, dans aucun deck. (D-74)
- [ ] AC3 — Étant donné une carte du même type et de même contenu déjà dans le deck choisi, quand j'importe, alors elle n'est pas ajoutée, et l'aperçu et le rapport le disent. (D-76)
- [ ] AC4 — Étant donné ces cartes identiques, quand je demande dans l'aperçu à les importer quand même, alors elles sont ajoutées. (D-76)
- [ ] AC5 — Étant donné une carte de même recto mais de verso différent, quand j'importe, alors elle est ajoutée et signalée. (D-76)
- [ ] AC6 — Étant donné un import dans un deck existant, quand il est fini, alors aucune carte déjà là n'a changé, ni la progression de personne. (D-74)
- [ ] AC7 — Étant donné le rapport d'un import Anki, quand je demande à importer un autre fichier dans un des decks remplis, alors ce deck est déjà choisi comme destination. (D-74)

#### Dependencies
s39-anki-preview

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Importer un deck Anki » (« Où importer ? »)
- Code : `import_anki` et `_sorted_out` (`services/imports.py`). AC7 existe pour CSV et Markdown (`web/app/import/import-report.tsx`), pas dans `anki-report.tsx`. Le tri des doublons du CSV ne connaît que recto/verso : un doublon Anki se juge aussi sur le type (à trous, deux sens).
- Tout ou rien : un seul refus annule l'import entier, dans une seule transaction.
- Contrat d'API : parcours complet.

### Story s41-anki-left-out-list — Télécharger ce qu'un import Anki n'a pas repris

Source: `docs/prd.md`, « Import » (rapport) ; D-74

**Parcours.** Mon import Anki est fini. Je télécharge la liste de ce qui n'a pas été repris, pour le compléter à la main.

#### Complexity
1

#### Acceptance criteria
- [ ] AC1 — Étant donné un import Anki qui n'a pas tout repris, quand j'ouvre le rapport et que je télécharge la liste, alors le fichier contient chaque élément du rapport avec sa raison, dans ma langue. (D-74, CA-57)
- [ ] AC2 — Étant donné un import Anki où tout a été repris, quand j'ouvre le rapport, alors le téléchargement n'est pas proposé. (D-74)

#### Dependencies
s26-import-anki

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Importer un deck Anki » (« Télécharger la liste »)
- Code : `web/app/import/anki-report.tsx`. Le bouton existe pour CSV et Markdown dans `import-report.tsx` (`saveFile`) : le mettre en commun. Rien à changer dans l'API.

### Story s42-before-deck-deletion — Exporter ou transmettre plutôt que supprimer

Source: `docs/prd.md`, « Partage et droits » (suppression d'un deck) ; D-56

**Parcours.** Je veux supprimer un deck. Avant que je confirme, l'app me rappelle que je peux l'exporter ou le confier à quelqu'un.

#### Complexity
2

#### Acceptance criteria
- [ ] AC1 — Étant donné un deck dont je suis le créateur, quand je demande à le supprimer, alors l'app me propose, avant la confirmation, de l'exporter pour Anki ou de transmettre le rôle de créateur. (D-56)
- [ ] AC2 — Étant donné cette proposition, quand je choisis d'exporter, alors le fichier est téléchargé, le deck n'est pas supprimé, et je peux encore confirmer ou renoncer. (D-56)
- [ ] AC3 — Étant donné cette proposition, quand je choisis de transmettre, alors j'arrive à l'écran où je propose le rôle, et le deck n'est pas supprimé. (D-56)
- [ ] AC4 — Étant donné un deck sans carte, quand je demande à le supprimer, alors l'export n'est pas proposé. (D-56)
- [ ] AC5 — Étant donné une session sans compte, quand je demande à supprimer un deck, alors ni l'export ni la transmission ne sont proposés, car les deux demandent un compte. (CA-54)

#### Dependencies
s16-delete-restore-deck, s27-export-data et s28-transfer-deck

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Supprimer un deck » (« Plutôt : exporter, transmettre »)
- Code : `DeleteDialog` dans `web/app/decks/[id]/deck-actions.tsx`. L'export est `/api/decks/{id}/anki`, la transmission est dans `/decks/{id}/access`. Rien à changer dans l'API.

### Story s45-rename-deck — Renommer un deck

Source: `docs/prd.md`, « Partage et droits » (droit d'édition) ; D-42

**Parcours.** Le nom de mon deck ne convient plus. Je le change depuis sa page, et tous ceux qui y ont accès voient le nouveau nom.

#### Complexity
2

#### Acceptance criteria
- [ ] AC1 — Étant donné un deck que je peux modifier, quand je le renomme, alors son nouveau nom apparaît dans mes decks, sur sa page, dans ses dossiers et au catalogue, chez tous ceux qui y ont accès. (D-42)
- [ ] AC2 — Étant donné un deck que je peux seulement lire, public compris, quand je veux le renommer, alors c'est refusé, API comprise, et l'écran ne le propose pas. (D-42)
- [ ] AC3 — Étant donné un nom vide ou trop long, quand je l'enregistre, alors il est refusé avec la limite, et l'ancien nom reste. (D-42)
- [ ] AC4 — Étant donné un deck en cours de suppression, quand je veux le renommer, alors c'est refusé, API comprise. (D-56)
- [ ] AC5 — Étant donné une session sans compte, quand je renomme un de mes decks, alors c'est accepté. (CA-54)
- [ ] AC6 — Étant donné un deck renommé, quand je le révise, alors ma progression, les droits de chacun et les copies n'ont pas changé. (D-42)

#### Dependencies
s02-review-cards et s12-delegate-rights

#### Agentic notes
- Écrans : aucune maquette. Reprendre le geste de « Renommer » une étiquette (`web/app/labels/[id]/label-actions.tsx`), dans le menu de la page du deck (`web/app/decks/[id]/deck-actions.tsx`, montré aujourd'hui au créateur seul).
- Code : `routes/decks.py`, `services/decks.py`. Le nom se vérifie comme à la création (`create_deck`, `deck_name_max_chars`). Pas de migration.
- Les noms déjà écrits ailleurs ne changent pas : une notification passée, un signalement et la mention « copié de » gardent l'ancien nom.
- Contrat d'API : parcours complet, malgré la complexité (`AGENTS.md`).

### Story s43-public-deck-date — Voir quand un deck public a été mis à jour

Source: `docs/prd.md`, « Partage et droits » (fiche d'un deck public) ; D-71, D-158

**Parcours.** Je cherche un deck au catalogue. Avant de l'ajouter ou de le copier, je vois s'il est à jour.

#### Complexity
2

#### Acceptance criteria
- [ ] AC1 — Étant donné un deck public, quand j'ouvre le catalogue ou la fiche du deck, alors je vois son nombre de cartes et la date de sa dernière mise à jour. (D-71)
- [ ] AC2 — Étant donné un deck public, quand une carte est ajoutée, modifiée, déplacée ou supprimée, ou que le deck est renommé, alors sa date de mise à jour change. (D-71)
- [ ] AC3 — Étant donné un deck public, quand quelqu'un le révise, l'ajoute à ses révisions, le copie ou lui met une étiquette personnelle, alors sa date de mise à jour ne change pas. (D-71)

#### Dependencies
s24-public-catalog et s45-rename-deck

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Publier, trouver, copier » (« à jour le 12/12/2026 »)
- Code : `CatalogDeck` (`services/catalog.py`), `store/catalog.py`, `web/app/catalog/page.tsx`, `web/app/decks/[id]/page.tsx`.
- **À confirmer au plan :** changer les étiquettes publiques ou la langue. Choix proposé : la date ne change pas, car les cartes n'ont pas changé.
- Un deck n'a aucune date de mise à jour en base : migration, remplie pour les decks existants avec la date de leur carte la plus récente.
- Les cartes d'exemple de la maquette ne sont pas à faire : la page du deck montre déjà ses cartes (D-158).
- Migration et contrat d'API : parcours complet, malgré la complexité (`AGENTS.md`).

### Story s44-report-while-reviewing — Signaler un deck public pendant la révision

Source: `docs/prd.md`, « Modération et administration » ; D-71

**Parcours.** En révisant un deck du catalogue, je tombe sur un contenu illicite. Je signale le deck depuis le menu de la carte, puis je reprends ma session.

#### Complexity
2

#### Acceptance criteria
- [ ] AC1 — Étant donné une carte d'un deck public créé par quelqu'un d'autre, quand j'ouvre le menu pendant la révision, alors je peux signaler le deck avec une catégorie et un texte. (D-71)
- [ ] AC2 — Étant donné ce signalement envoyé, quand je reviens à ma session, alors je suis à la même carte et mes notes sont gardées ; le signalement est dans « Mes signalements ». (CA-51, D-71)
- [ ] AC3 — Étant donné une session qui mélange plusieurs decks, quand je signale depuis une carte, alors c'est bien le deck de cette carte qui est signalé. (D-71)
- [ ] AC4 — Étant donné une carte d'un deck privé ou d'un deck que j'ai créé, quand j'ouvre le menu, alors signaler le deck n'est pas proposé. (D-71)
- [ ] AC5 — Étant donné une session sans compte, quand j'ouvre le menu, alors signaler le deck n'est pas proposé, et l'API le refuse. (CA-54)

#### Dependencies
s25-report-moderate

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Signaler un deck et suivre son signalement »
- Code : le menu est dans `web/components/review/review-session.tsx`, à côté de « Signaler une erreur » (`ReportError`) : les deux textes doivent bien se distinguer. Le formulaire existe dans `web/app/decks/[id]/report`. Reprendre son texte sur qui voit le signalement, que s52 change (D-162).
- La session ne sait pas aujourd'hui si le deck d'une carte est public et créé par un autre : à ajouter à la réponse.
- Contrat d'API : parcours complet, malgré la complexité (`AGENTS.md`).

## Se connecter sans Google

Source : l'intention acceptée [i001-internal-sign-in](intents/i001-internal-sign-in.md). Elle change des règles du PRD ; les décisions D-159 à D-163 l'emportent sur lui. La story qui livre un changement met à jour, dans la même PR, les lignes concernées de `docs/prd.md`, `docs/architecture.md`, `docs/deployment.md` et `AGENTS.local.md` (puis `AGENTS.md`).

**Avant la première mise en ligne : s46 à s50, puis s52.** Les stories s51 et s53 peuvent suivre. s52 n'attend pas : sinon, des signalements seraient envoyés sous une promesse que l'app ne tiendrait plus.

### Story s46-password-sign-in — S'inscrire et se connecter avec un mot de passe

Source: `docs/intents/i001-internal-sign-in.md` ; D-159, D-163

**Parcours.** J'ai essayé l'app sans compte. Je m'inscris avec un pseudonyme, une adresse e-mail et un mot de passe, et je garde mes decks. Sur un autre appareil, je me connecte et je les retrouve. L'instance n'a aucun réglage Google.

#### Complexity
4

#### Acceptance criteria
- [ ] AC1 — Étant donné une configuration de production sans aucun réglage Google, quand l'app démarre, alors elle démarre, propose de s'inscrire et de se connecter avec un mot de passe, et ne propose pas Google. (D-159)
- [ ] AC2 — Étant donné une configuration de production sans authentification, avec le faux Google ou avec Google, quand l'app démarre, alors elle refuse et dit pourquoi. (CA-61, D-159)
- [ ] AC3 — Étant donné des decks et une progression créés sans compte, quand je m'inscris avec un pseudonyme, une adresse, un mot de passe et l'âge minimum déclaré, alors je suis connecté et ils sont sur mon compte. (CA-54, D-159)
- [ ] AC4 — Étant donné une inscription sans pseudonyme, sans adresse valable, sans l'âge déclaré ou avec un mot de passe trop court, quand je l'envoie, alors l'app dit ce qui manque, aucun compte n'est créé et rien n'est gardé. (CA-41, CA-42, D-159)
- [ ] AC5 — Étant donné un pseudonyme ou une adresse déjà pris, même écrits avec d'autres majuscules, quand je m'inscris avec, alors c'est refusé et l'app dit lequel des deux est pris. (D-159)
- [ ] AC6 — Étant donné mon compte, quand je me connecte sur un autre appareil avec mon pseudonyme, ou avec mon adresse, et mon mot de passe, alors je retrouve mes decks et ma progression. (D-159)
- [ ] AC7 — Étant donné un compte qui n'existe pas et un compte dont le mot de passe est faux, quand j'essaie de me connecter, alors la réponse est la même, API comprise. (D-159)
- [ ] AC8 — Étant donné trop d'essais ratés avec un même identifiant saisi, quand j'essaie encore avec lui, même avec le bon mot de passe, alors c'est refusé pour un temps ; la réponse est la même si le compte n'existe pas, et un blocage sur une adresse ne dit rien du pseudonyme qui va avec. (D-60, D-159)
- [ ] AC9 — Étant donné un compte, quand on lit la base, les réponses de l'API, l'export de mes données et les journaux, alors le mot de passe n'y est jamais en clair, et son empreinte n'est que dans la base. (D-159)
- [ ] AC10 — Étant donné un partage ou une invitation de groupe en attente pour une adresse, quand une personne s'inscrit avec cette adresse, alors elle n'obtient aucun accès, aucune invitation et aucune notification. (D-163)
- [ ] AC11 — Étant donné un compte en cours de suppression, quand je me connecte avec mon mot de passe, alors je peux seulement annuler ; une fois le compte effacé, l'empreinte et l'adresse ont disparu, et l'adresse peut resservir. (CA-55, D-80)
- [ ] AC12 — Étant donné l'écran d'inscription, quand je le lis, alors il dit qu'un mot de passe oublié fait perdre le compte. (D-160)

#### Dependencies
s10-google-sign-in et s29-delete-account

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Essayer l'app sans compte, puis se connecter », « Créer son compte et choisir son pseudonyme ». Ils montrent Google : l'inscription et la connexion par mot de passe sont à dessiner.
- Code : `config.py` (`auth_mode`, `_holes_in_production`), `routes/auth.py`, `services/accounts.py` (`create_account`, `_enter` : reprise des decks et nouvelle session, à garder), `services/limits.py`, `store/accounts.py`, `store/account_deletions.py` (`make_tombstone`), `web/app/sign-in/`.
- **Risque :** cette story ouvre la porte de l'app. Un test de refus par règle, et une revue de sécurité avant la fusion.
- **Piège, adresse non vérifiée :** le code suppose partout que Google l'a vérifiée. À reprendre : `store/access.py` (jointure sur `Invitation.email`), `waiting_for` et `delete_answered` (`store/groups.py`), `tell_waiting_shares`, `find_by_email` (`services/sharing.py`, `services/groups.py`). « Vérifiée » se note par compte, pas par mode : Google arrivera à côté. Un `google_id` rempli le dit déjà : pas de colonne en plus.
- **Piège, tests :** les tests de l'API et du navigateur se connectent par le faux Google (`AUTH_MODE=mock`), qui reste. Choix proposé : en développement, le mode `mock` propose aussi le mot de passe, pour essayer les deux sur la même stack.
- **Piège, temps de réponse :** faire le même calcul d'empreinte quand le compte n'existe pas, sinon la durée dit s'il existe.
- **Si le plan dépasse une dizaine de tâches ou les 25 tests, on découpe :** s'inscrire et se connecter d'abord, puis la limite des essais (AC8 seul). Les deux avant la mise en ligne.
- **Piège, compteur :** compter par identifiant saisi (pseudonyme ou adresse, sans tenir compte des majuscules), jamais par compte. Le pseudonyme ignore aussi les accents, les espaces autour et le `@` : compter sur sa forme nettoyée, sinon chaque variante donne une nouvelle série d'essais. Un compteur commun dirait à qui est une adresse. Au pire, une personne a deux fois plus d'essais.
- **Piège, blocage :** un tiers peut bloquer l'identifiant de quelqu'un. L'attente est courte, et elle ne bloque ni les codes de secours ni une personne déjà connectée (D-160). Prévoir aussi une limite par adresse IP, jamais écrite en clair (D-134). Le compteur existant (`services/limits.py`) compte à la minute : il ne suffit pas pour 15 minutes.
- L'empreinte se fait avec une fonction lente faite pour les mots de passe. `cryptography` est déjà une dépendance et la bibliothèque standard a `scrypt` : pas de nouveau paquet, à vérifier au plan.
- L'unicité de l'adresse ne doit pas faire échouer la migration : aujourd'hui, deux comptes peuvent avoir la même.
- **Piège, Google :** Google et son faux créent un compte sans regarder si un autre a déjà l'adresse ; le vrai Google remplace aussi l'adresse d'un compte à chaque connexion. Choix proposé : la règle vaut pour tous les comptes, et une adresse déjà prise est refusée. Relier deux comptes viendra avec Google.
- Le mot de passe a au moins 16 caractères, réglable (D-159).
- **À confirmer au plan**, réglable aussi : 5 essais ratés, puis 15 minutes d'attente.
- Le guide de mise en ligne perd son étape « Le client Google » et les variables `GOOGLE_*`.
- Dans `docs/prd.md` : ajouter la ligne « Se connecter sans Google » (s46 à s53) au tableau du périmètre, et reprendre CA-42, qui parle du compte Google.
- Le texte `aboutEmail` (« Celle de votre compte Google »), sur la page « Moi » et à l'inscription, devient faux : le changer ici.
- Migration, écrans nouveaux et contrat d'API : parcours complet.

### Story s47-change-password — Changer son mot de passe

Source: `docs/intents/i001-internal-sign-in.md` ; D-160

**Parcours.** Je pense que quelqu'un connaît mon mot de passe. Je le change dans mon compte, et mes autres appareils sont déconnectés.

#### Complexity
2

#### Acceptance criteria
- [ ] AC1 — Étant donné mon compte, quand je donne mon mot de passe actuel et un nouveau, alors le nouveau me connecte et l'ancien ne me connecte plus. (D-160)
- [ ] AC2 — Étant donné deux appareils connectés, quand je change de mot de passe sur l'un, alors l'autre est déconnecté et le premier reste connecté. (D-160)
- [ ] AC3 — Étant donné un mot de passe actuel faux, quand j'en veux un nouveau, alors c'est refusé, API comprise, et les essais sont limités. (D-159)
- [ ] AC4 — Étant donné un nouveau mot de passe trop court, quand je l'enregistre, alors il est refusé avec la limite, et l'ancien reste. (D-159)
- [ ] AC5 — Étant donné une session sans compte, quand elle appelle cette fonction, alors c'est refusé, API comprise. (D-159)
- [ ] AC6 — Étant donné une connexion bloquée par trop d'essais ratés, quand je change mon mot de passe depuis un appareil déjà connecté, alors c'est accepté. (D-160)

#### Dependencies
s46-password-sign-in

#### Agentic notes
- Écrans : aucune maquette. Le formulaire va près de « Profil » (`web/app/me/profile`).
- Code : `services/accounts.py`, `store/sessions.py`. `sign_out_everywhere` (`store/sessions.py`) ferme toutes les sessions, celle en cours comprise. L'appareil utilisé en reçoit une neuve, et reste donc connecté : qui connaît le mot de passe a peut-être aussi la session.
- « Retaper son mot de passe » sert aussi à s48, s51 et s53 : une seule fonction. Ses essais ont leur propre compteur, à part de la connexion : un tiers ne peut pas bloquer une personne déjà connectée.
- Un compte du faux Google n'a pas de mot de passe : l'écran ne propose pas de le changer.
- Ce que deviennent les codes de secours et les questions après un changement est dans s48 et s53.
- Contrat d'API : parcours complet, malgré la complexité (`AGENTS.md`).

### Story s48-recovery-codes — Retrouver son compte avec un code de secours

Source: `docs/intents/i001-internal-sign-in.md` ; D-160

**Parcours.** À l'inscription, l'app me donne des codes de secours, que je range. Le jour où j'oublie mon mot de passe, un code me permet d'en choisir un autre.

#### Complexity
4

#### Acceptance criteria
- [ ] AC1 — Étant donné une inscription, quand mon compte est créé, alors l'app me montre mes codes de secours, que je peux copier, et dit que sans mot de passe ni code le compte est perdu. (D-160)
- [ ] AC2 — Étant donné un mot de passe oublié, quand je donne mon pseudonyme ou mon adresse, un code et un nouveau mot de passe, alors je suis connecté, mes autres appareils sont déconnectés, et l'app me donne de nouveaux codes ; les anciens, celui-ci compris, ne marchent plus. (D-160)
- [ ] AC3 — Étant donné un code faux, un code déjà utilisé ou un compte qui n'existe pas, quand j'essaie, alors la réponse est la même, API comprise, et les essais sont limités. (D-159, D-160)
- [ ] AC4 — Étant donné mon compte, quand je retape mon mot de passe, alors je revois mes codes ; sans mot de passe, ou avec un faux, l'API n'en donne aucun. (D-160)
- [ ] AC5 — Étant donné des codes, quand on lit la base, les autres réponses de l'API, l'export de mes données et les journaux, alors aucun code n'y est lisible. (D-160)
- [ ] AC6 — Étant donné un compte, avec ou sans codes, quand je retape mon mot de passe et que j'en demande de nouveaux, alors je les reçois et les anciens ne marchent plus. (D-160)
- [ ] AC7 — Étant donné un compte effacé, quand on lit la base, alors ses codes n'y sont plus. (D-80)
- [ ] AC8 — Étant donné mon compte, quand j'y change mon mot de passe, alors l'app me donne de nouveaux codes et les anciens ne marchent plus. (D-160)
- [ ] AC9 — Étant donné une connexion bloquée par trop d'essais ratés, quand je donne un bon code, alors il marche. (D-160)
- [ ] AC10 — Étant donné des codes devenus illisibles, quand je veux les revoir, alors l'app le dit et me propose d'en demander de nouveaux. (D-160)

#### Dependencies
s47-change-password

#### Agentic notes
- Écrans : aucune maquette. À dessiner : les codes après l'inscription, « Mot de passe oublié », les codes dans le compte.
- **Risque :** ces codes ouvrent le compte et doivent pouvoir se relire. Une fuite de la base et du secret de l'app les donnerait tous.
- **Piège, clé :** les codes se relisent, donc ils sont chiffrés et non réduits à une empreinte. La clé vient de `Context.key_for` (`services/context.py`), donc de `SESSION_SECRET` : le changer rend tous les codes illisibles (AC10). À écrire à l'étape 8 de `docs/deployment.md`, qui conseille ce changement sans avertir.
- **Piège, deux essais à la fois :** un code ne sert qu'une fois, même envoyé deux fois au même instant.
- Les codes ne vont jamais dans ce que le navigateur garde pour l'usage hors ligne.
- Les codes changent avec le mot de passe : sinon, une personne qui connaissait l'ancien garde un moyen d'entrer. Un compte créé avant cette story n'a pas de codes : il les demande par AC6.
- Un code est long et tiré au hasard : la limite d'essais peut se compter par adresse IP plutôt que par compte, pour qu'un tiers ne bloque personne.
- **À confirmer au plan :** le nombre de codes, réglable. Un code utilisé remplace toute la série : en avoir plusieurs sert seulement à les ranger à plusieurs endroits. L'écran le dit. Choix proposé : 8.
- Migration, écrans nouveaux et contrat d'API : parcours complet.

### Story s49-first-admin — Devenir le premier administrateur

Source: `docs/intents/i001-internal-sign-in.md` ; D-161

**Parcours.** Je viens de mettre l'app en ligne. J'ai mis un code d'installation dans la configuration. Je m'inscris, je saisis ce code, et je peux traiter les signalements.

#### Complexity
3

#### Acceptance criteria
- [ ] AC1 — Étant donné un code d'installation dans la configuration, quand je le saisis avec mon compte, alors je suis administrateur et la modération s'ouvre. (D-161)
- [ ] AC2 — Étant donné un code qui a déjà servi, quand quelqu'un le saisit, alors c'est refusé, même après un redémarrage, et même s'il n'y a plus d'administrateur. (D-161)
- [ ] AC3 — Étant donné un code faux, déjà utilisé ou absent de la configuration, quand je le saisis, alors la réponse est la même, API comprise, et les essais sont limités. (D-161)
- [ ] AC4 — Étant donné une configuration de production avec un code trop court, quand l'app démarre, alors elle refuse et dit pourquoi ; sans code, elle démarre. (D-161)
- [ ] AC5 — Étant donné une session sans compte, quand elle saisit le bon code, alors c'est refusé, API comprise, et le code peut encore servir. (D-161)
- [ ] AC6 — Étant donné un administrateur qui change de pseudonyme, quand une autre personne prend l'ancien, alors le rôle reste au premier et l'autre n'a rien. (D-161)
- [ ] AC7 — Étant donné un compte qui n'a pas le rôle, même nommé dans l'ancienne variable `ADMIN_GOOGLE_IDS`, quand il demande la modération, alors c'est refusé, API comprise. (CA-98, D-161)
- [ ] AC8 — Étant donné un administrateur dont le compte est effacé, quand on lit la base, alors le rôle a disparu avec lui. (D-80)
- [ ] AC9 — Étant donné un code qui a déjà servi, quand une nouvelle valeur le remplace dans la configuration et que je la saisis, alors je suis administrateur, même s'il en reste un autre. (D-161)
- [ ] AC10 — Étant donné le dernier administrateur, quand il supprime son compte, alors l'app l'avertit qu'il ne restera aucun administrateur ; s'il confirme, c'est accepté. (D-161)

#### Dependencies
s46-password-sign-in et s25-report-moderate

#### Agentic notes
- Écrans : aucune maquette. Choix proposé : une page à part, dont l'adresse est dans `docs/deployment.md` et vers laquelle l'app ne mène pas.
- Code : `is_admin` (`services/reports.py`) et `read_profile` (`services/accounts.py`) lisent aujourd'hui la configuration ; les deux passent à la base. `config.py` : `admin_google_ids` et `admins` disparaissent, le code suit la règle de `SECRET_MIN_CHARS`.
- **Piège, deux personnes à la fois :** une seule obtient le rôle.
- **Piège, tests :** `signInAsAdmin` (`e2e/tests/app.ts`) compte sur `ADMIN_GOOGLE_IDS`, et des tests qui tournent ensemble partagent ce compte. Le premier saisira le code. `ADMIN_GOOGLE_IDS` est aussi dans `api/tests/conftest.py`, `test_reports.py`, `test_config.py`, `test_contract.py`, `docker-compose.yml` et `.env.example`.
- La base garde l'empreinte de **tous** les codes utilisés, jamais les codes, même quand le compte qui s'en est servi est effacé : une ancienne valeur ne ressert pas.
- AC10 : l'avertissement va dans l'aperçu de suppression (`preview`, `services/account_deletion.py`).
- AC9 est le recours si l'unique administrateur perd son compte. Qui change la configuration est déjà maître de l'instance.
- « Nommer les administrateurs » est à réécrire dans `docs/deployment.md`, et « Deux administrateurs nommés » à retirer de ses « Open points ».
- Droits, migration et contrat d'API : parcours complet.

### Story s50-no-email-sharing — Partager sans adresse e-mail

Source: `docs/intents/i001-internal-sign-in.md` ; D-163

**Parcours.** Je partage un deck ou j'invite dans un groupe. L'app me demande un pseudonyme et ne me propose plus une adresse, qui n'ouvrirait rien.

#### Complexity
2

#### Acceptance criteria
- [ ] AC1 — Étant donné une instance sans Google, quand je partage un deck, une carte ou un dossier avec une adresse, alors c'est refusé, API comprise, aucune invitation n'est gardée, et l'app me dit d'utiliser un pseudonyme. (D-163)
- [ ] AC2 — Étant donné une liste collée dans un groupe avec des pseudonymes et des adresses, quand je vois l'aperçu, alors les adresses sont dans les lignes non reconnues ; quand je confirme, alors seuls les pseudonymes sont invités. (CA-43, D-163)
- [ ] AC3 — Étant donné une adresse qui a un compte et une qui n'en a pas, quand je les essaie, alors la réponse est la même, API comprise. (D-62)
- [ ] AC4 — Étant donné une instance sans Google, quand j'ouvre les écrans de partage et d'invitation, alors ils ne parlent plus d'adresse e-mail. (D-163)
- [ ] AC5 — Étant donné une instance avec le faux Google, quand je partage avec une adresse, alors tout marche comme avant. (CA-40, D-163)

#### Dependencies
s46-password-sign-in, s11-share-deck et s20-create-group

#### Agentic notes
- Code : `share` (`services/sharing.py`), `_read` et `_invite` (`services/groups.py`), `domain/groups/invitees.py`. Textes : « Pseudonyme ou e-mail » (`to`), `shared`, `inviteesHint`, `person_unknown` dans `web/messages/`.
- Le site doit savoir si l'instance vérifie les adresses : à ajouter à `routes/instance.py`, à côté de `fake_sign_in`.
- **Piège :** le code des invitations par adresse reste, il servira avec Google. Il s'éteint, il ne se supprime pas.
- Dans `docs/prd.md`, CA-40 et la partie « adresses » de CA-43 ne sont plus vérifiables en production : y noter « avec Google seulement ».
- Contrat d'API : parcours complet, malgré la complexité (`AGENTS.md`).

### Story s52-admin-own-reports — Traiter les signalements de ses propres decks

Source: `docs/intents/i001-internal-sign-in.md` ; D-162

**Parcours.** Je suis le seul administrateur et un de mes decks est signalé. Je vois le signalement et je le traite, au lieu de le laisser attendre.

#### Complexity
2

#### Acceptance criteria
- [ ] AC1 — Étant donné un signalement sur un deck que j'ai créé, quand j'ouvre la modération comme administrateur, alors je vois qui l'a envoyé, son texte et ses commentaires, et je peux répondre et le traiter. (D-162)
- [ ] AC2 — Étant donné un deck que j'ai créé, quand je le retire du catalogue ou que j'autorise à le republier comme administrateur, alors c'est accepté. (D-162)
- [ ] AC3 — Étant donné un deck dont j'ai transmis le rôle de créateur, quand il est signalé, alors je vois et je traite aussi ce signalement comme administrateur. (D-162)
- [ ] AC4 — Étant donné un créateur qui n'est pas administrateur, quand son deck est signalé, alors il n'apprend ni qui, ni le texte, ni les commentaires, API comprise. (CA-50, CA-51, D-73)
- [ ] AC5 — Étant donné le formulaire de signalement, quand je le lis, alors il dit que les administrateurs voient mon pseudonyme et mon texte, même si le deck est à l'un d'eux. (D-162)

#### Dependencies
s25-report-moderate et s49-first-admin

#### Agentic notes
- Code : `_not_on_my_deck`, `_not_mine` et `list_reports` (`services/reports.py`), `all_reports` (`store/reports.py`, `seen_by`). Des tests existants vérifient l'inverse : ils changent avec D-162.
- **Piège, promesse fausse :** le formulaire dit aujourd'hui que le créateur « ne saura jamais que c'est vous » (vérifié par `e2e/tests/moderation.spec.ts`). Avec D-162, c'est faux si le créateur est administrateur. Le nouveau texte est le même pour tous les decks : il ne dit pas qui est administrateur.
- `former_creator_ids` et `deck_creator_id` ne servent plus à ce refus. Les colonnes restent, pour la version précédente (D-145).
- Droits : parcours complet, malgré la complexité (`AGENTS.md`).

### Story s51-name-admins — Nommer d'autres administrateurs

Source: `docs/intents/i001-internal-sign-in.md` ; D-161

**Parcours.** J'administre l'instance. Je nomme une autre personne pour m'aider, et je peux lui retirer ce rôle.

#### Complexity
3

#### Acceptance criteria
- [ ] AC1 — Étant donné un administrateur, quand il retape son mot de passe et donne un pseudonyme exact, alors cette personne est administrateur. (D-161)
- [ ] AC2 — Étant donné un administrateur, quand il veut nommer ou retirer quelqu'un sans son mot de passe, ou avec un faux, alors c'est refusé, API comprise, et les essais sont limités. (D-161)
- [ ] AC3 — Étant donné un pseudonyme que personne n'a, quand un administrateur le donne, alors c'est refusé et l'app le dit. (D-161)
- [ ] AC4 — Étant donné deux administrateurs, quand l'un retape son mot de passe et retire le rôle à l'autre, alors la modération lui est refusée tout de suite, API comprise. (D-161)
- [ ] AC5 — Étant donné un seul administrateur, quand il veut se retirer le rôle, alors c'est refusé, API comprise. (D-161)
- [ ] AC6 — Étant donné une personne qui n'est pas administrateur, quand elle veut voir la liste, nommer ou retirer, alors c'est refusé, API comprise. (CA-98)
- [ ] AC7 — Étant donné la liste des administrateurs, quand un administrateur l'ouvre, alors il n'y trouve que des pseudonymes : ni nom, ni adresse, API comprise. (CA-39)
- [ ] AC8 — Étant donné un seul administrateur, quand il ouvre la modération et la liste des administrateurs, alors aucun message ne lui demande d'en nommer un deuxième. (D-161)

#### Dependencies
s47-change-password et s49-first-admin

#### Agentic notes
- Écrans : aucune maquette. La liste va dans la modération (`web/app/moderation`).
- Code : la vérification du mot de passe vient de s47.
- **Piège, dernier administrateur :** deux administrateurs qui se retirent le rôle l'un à l'autre au même instant n'en laissent aucun. Le contrôle et l'écriture vont dans la même transaction. Un compte en cours de suppression ne compte pas comme administrateur restant.
- **Piège, tests :** un compte du faux Google n'a pas de mot de passe, il ne peut donc nommer personne. Ces tests partent d'un compte à mot de passe.
- Droits et contrat d'API : parcours complet.

### Story s53-security-questions — Retrouver son compte avec des questions

Source: `docs/intents/i001-internal-sign-in.md` ; D-160

**Parcours.** J'ai configuré des questions de sécurité. J'ai perdu mon mot de passe et mes codes. Je réponds, je choisis un nouveau mot de passe, et il marche 48 heures plus tard, sauf si quelqu'un l'annule depuis mon compte.

#### Complexity
4

#### Acceptance criteria
- [ ] AC1 — Étant donné les paramètres de mon compte, quand je retape mon mot de passe et que je choisis des questions et leurs réponses, alors elles sont enregistrées ; je peux les changer ou les retirer de la même façon. (D-160)
- [ ] AC2 — Étant donné de bonnes réponses et un nouveau mot de passe, quand je les envoie, alors l'app dit quand il marchera ; avant cette date, il ne me connecte pas et l'ancien marche encore. (D-160)
- [ ] AC3 — Étant donné une demande que personne n'a annulée, quand le délai est passé, alors le nouveau mot de passe me connecte, l'ancien ne marche plus, les autres appareils sont déconnectés et l'app me donne de nouveaux codes de secours. (D-160)
- [ ] AC4 — Étant donné une demande en cours, quand j'ouvre l'app sur un appareil connecté, alors je suis prévenu et je peux l'annuler ; annulée, son mot de passe ne marche jamais. (D-160)
- [ ] AC5 — Étant donné une réponse fausse, un compte sans question ou un compte qui n'existe pas, quand j'essaie, alors la réponse est la même, API comprise, et les essais sont limités. (D-159, D-160)
- [ ] AC6 — Étant donné une demande en cours, quand le mot de passe est changé dans le compte ou avec un code de secours, alors la demande est annulée et son mot de passe ne marche jamais. (D-160)
- [ ] AC7 — Étant donné une réponse, quand je l'écris avec d'autres majuscules ou accents, alors elle est acceptée ; quand on lit la base, l'API, l'export ou les journaux, alors elle n'y est jamais en clair. (D-160)
- [ ] AC8 — Étant donné un compte effacé, quand on lit la base, alors ses questions, ses réponses et sa demande n'y sont plus. (D-80)
- [ ] AC9 — Étant donné des questions configurées, quand mon mot de passe change, quelle que soit la façon, alors elles ne servent plus et l'app me propose d'en choisir de nouvelles. (D-160)
- [ ] AC10 — Étant donné les réglages de notifications, quand je les ouvre, alors l'annonce d'une demande est activée et bloquée, avec sa raison. (D-117, D-160)
- [ ] AC11 — Étant donné l'inscription, quand l'app me montre mes codes, alors elle dit que le compte est perdu sans mot de passe, ni code, ni question configurée. (D-160)

#### Dependencies
s48-recovery-codes et s15-notifications

#### Agentic notes
- Écrans : aucune maquette. À dessiner : les questions dans les paramètres du compte, la demande à côté du code de secours, l'annulation.
- **Si le plan dépasse une dizaine de tâches ou les 25 tests, on découpe :** configurer ses questions, puis s'en servir avec le délai et l'annulation. À mettre en ligne ensemble : la première partie seule ne sert à rien.
- **Risque :** des réponses se devinent. Le délai et l'annulation sont la vraie protection : sans eux, cette story affaiblit tous les comptes.
- Les essais se comptent par identifiant saisi, comme à la connexion (s46).
- **Piège, questions qui parlent :** montrer les questions d'un compte dit qu'il existe, et aide à deviner. Choix proposé : la personne choisit elle-même ses questions dans la liste commune, puis répond.
- **Piège, rien ne tourne en arrière-plan** (D-142) : la demande prend effet quand elle est lue après l'heure prévue, sans attendre le passage quotidien.
- AC10 : l'ajouter à `IMPOSED` (`domain/notifications/kinds.py`), et passer de trois à quatre dans `docs/prd.md` (« Notifications »).
- AC9 : une personne qui connaissait le mot de passe a pu choisir ces questions elle-même. D'où leur retrait.
- Les réponses sont gardées comme un mot de passe : une empreinte lente, jamais un texte qui se relit.
- **À confirmer au plan :** 3 questions, toutes à répondre ; délai de 48 heures ; une seule demande à la fois. Tout est réglable.
- Migration, écrans nouveaux et contrat d'API : parcours complet.

## À venir

Une nouveauté commence par `/ztp-intent`, puis `/ztp-stories <id>` l'ajoute ici. Un bug reste dans les issues GitHub : `/ztp-flow ticket:<n°>`.

Idées déjà notées, sans décision : « Idées hors lot » de `assets/archives/lots.md`, sauf les règles ci-dessus, et « Pour plus tard » (P-1 à P-6) de `assets/archives/docs/DECISIONS.md`.
