# User Stories — Learning App

> One story = one shippable slice, written to be executed by an agent.
> Id format: `s<number>-<short-slug>` — reused in every pipeline file and in the branch name.
> **Next unused number: s31.** `s30` est pris par une correction (`docs/tickets/`).

## Lire l'état des stories

- **s01 à s29 sont livrées** : fusionnées dans `dev` par la PR 20, pas encore en production. État : « merged — production not evidenced ». Elles ont été faites avant ces fichiers : pas de recherche, de plan ni de revue à leur nom, et il n'en manque pas. Aucune commande du cycle n'est à lancer dessus.
- Une story peut commencer dès que ses dépendances sont fusionnées dans `dev`.
- Un seul critère reste ouvert : AC2 de `s08-phone-offline`, installer l'app sur de vrais téléphones (CA-99). Il se vérifie en ligne : voir « Open points » de `docs/deployment.md`.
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
- [x] AC5 — Étant donné un deck qui présente 0 carte, quand je demande à le réviser, alors ses cartes me sont proposées, sauf les suspendues. (CA-09)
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
- [x] AC5 — Étant donné un deck auquel je perds l'accès, quand il m'est rendu, alors j'avais été prévenu de la perte et je retrouve ma progression. (CA-48)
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
- [x] AC1 — Étant donné mon compte, quand j'exporte mes données, alors le fichier contient mes decks, mes cartes, mes étiquettes et ma progression. (CA-52)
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
- [x] AC3 — Étant donné un deck dont j'étais le créateur, quand mon compte est effacé, alors le rôle est proposé au propriétaire que j'ai désigné, sinon au plus ancien propriétaire, sinon à l'utilisateur qui y a accès depuis le plus longtemps, hors lecture publique. (CA-85)
- [x] AC4 — Étant donné un label dont j'étais le créateur, quand mon compte est effacé, alors il est proposé au propriétaire que j'ai désigné, sinon au plus ancien propriétaire, puis modérateur, gestionnaire, éditeur, lecteur. (CA-87)
- [x] AC5 — Étant donné une succession en cours, quand la personne refuse ou ne répond pas à temps, alors le rôle est proposé à la suivante ; en attendant, l'objet garde ses propriétaires et ses droits, et personne ne peut le supprimer. (CA-86)
- [x] AC6 — Étant donné un deck ou un label auquel personne d'autre n'a accès, quand mon compte est effacé, alors il est effacé ; les cartes que j'ai créées dans un deck passent au créateur de ce deck, ou sont effacées avec lui. (CA-88)

#### Dependencies
s20-create-group et s28-transfer-deck

#### Agentic notes
- Écrans, dans `docs/storyboards.html` : « Supprimer son compte »

## Reste à faire

Trois règles de `docs/prd.md`, décidées, mais pas codées. Pas encore découpées en stories : `/ztp-stories` leur donnera un numéro, des critères et une complexité.

| Règle | Ce qui existe | Ce qui manque |
|---|---|---|
| Suppression de compte, vue par les autres (D-80) | Le délai d'annulation et la succession marchent ; la personne concernée voit « Suppression en cours » | Les autres ne voient ni le pseudonyme barré avec « suppression en cours », ni « compte supprimé », ni « succession en cours » sur l'objet |
| Délai pour accepter le rôle de créateur (D-67) | Un délai pour toute l'instance (`TRANSFER_ACCEPT_DAYS`) | Le réglage dans chaque deck et chaque label |
| Filtres du suivi de classe | Nom ou pseudonyme, deck, ajout, part acquise | Le filtre par dernière révision |

## À venir

Aucune story pour l'instant. Une nouveauté commence par `/ztp-intent`, puis `/ztp-stories <id>` l'ajoute ici. Un bug reste dans les issues GitHub : `/ztp-flow ticket:<n°>`.

Idées déjà notées, sans décision : « Idées hors lot » de `assets/archives/lots.md`, sauf les trois règles ci-dessus, et « Pour plus tard » (P-1 à P-6) de `assets/archives/docs/DECISIONS.md`.
