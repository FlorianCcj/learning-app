# PRD — Learning App

> Référence produit : périmètre, règles, exclusions et critères d'acceptation. Repris tel quel de l'intention d'origine (`assets/archives/docs/INTENT.md`), mise au format de zero-to-prod. Une évolution passe par `/ztp-intent`. Les décisions citées (D-xx) sont dans `docs/decisions/` : D-58 est le fichier `058-…`.

## Idea validation

Une app de révision par flash cards, pour plusieurs utilisateurs.
Je crée des decks de cartes, je les révise, et la répétition espacée me repose chaque carte au bon moment.
Je crée mes cartes à la main, je les importe depuis un fichier, ou j'importe un deck Anki.
Mes decks sont privés par défaut. Je peux partager un deck ou une carte avec un utilisateur ou avec tous les porteurs d'un label, mettre un deck en public et déléguer des droits sur ce que je gère.
Je pose des labels sur les cartes, les decks et les utilisateurs, et je m'en sers pour donner des droits en bloc.
Sans compte, je peux déjà utiliser l'app, sans enregistrer de fichier.

### Problem
Non renseigné : l'intention d'origine décrit le produit, pas le problème ni ce qu'il coûte aujourd'hui. À compléter avec la personne, sans l'inventer.

### Target users
Des personnes qui révisent seules, avec ou sans compte ; des personnes qui partagent leurs decks ; des classes, avec une personne qui enseigne et des élèves de 15 ans et plus (D-89), ou sans compte par un lien de lecture (D-97).

### Hypothesis to verify
Non renseignée : aucune hypothèse ni signal mesurable n'a été fixé. À compléter avec la personne.

## Starting point
- Situation: existing codebase
- Product type: web application

## Reference
Anki, pour le format des cartes à trous et des fichiers `.apkg` seulement. Hors de ce que l'app reprend : la synchronisation et la progression (voir « Out of scope »).

## Perimeter

### In scope (core loop)

Ce périmètre est livré dans `dev` (stories s01 à s29), sauf des règles pas encore codées, découpées en s31 à s45, et des défauts suivis dans les issues : voir « Reste à faire » dans `docs/stories.md`. La complexité de s01 à s29 n'a pas été notée à l'époque.

| Feature | Stories |
|---|---|
| Réviser seul : decks, cartes, import CSV et Markdown, sessions, examens, étiquettes, téléphone, réglages, connexion Google | s01 à s10 |
| Partager : decks, cartes, dossiers, droits, notifications, corbeille, lien de lecture | s11 à s19 |
| La classe : groupes, invitations, codes, suivi | s20 à s23 |
| Ouvrir au public : catalogue, signalements, Anki, export, transmission, suppression de compte | s24 à s29 |
| Finir la classe : filtres du suivi, plusieurs propriétaires, modération, transmission d'un groupe | s31, s36 à s38 |
| Finir le partage : délai de transmission, suppression de compte vue par les autres, avant de supprimer un deck, renommer un deck | s32 à s35, s42, s45 |
| Finir l'import Anki : aperçu, destination, liste à télécharger | s39 à s41 |
| Finir le catalogue : date de mise à jour, signaler pendant la révision | s43, s44 |
| Se connecter sans Google : mot de passe, codes de secours, premier administrateur, partage sans adresse | s46 à s53 |

### Out of scope

Pas d'IA : ni génération de cartes, ni tuteur.
Pas d'app mobile native : le site est responsive et installable en PWA.
Pas de synchronisation avec Anki ou AnkiWeb ; la progression n'est ni reprise d'Anki, ni exportée vers Anki.
Pas de fichier enregistré pour un usage anonyme.
Pas de sous-decks.
Pas encore d'indices sur les cartes, de tutoriel, de FAQ ni de rappel de révision : à traiter plus tard.
Pas encore d'images ni de sons : la première version est en texte seul. D'ici là, l'import Anki les ignore et les signale dans le rapport, et les exports n'en contiennent pas. Ce que ce document dit des images, des sons et des médias s'appliquera quand ils seront ajoutés.
Pas de paiement.
Plus de sources PDF découpées en sections ni de quiz à choix : la version précédente de cette intention est abandonnée (voir D-01).

## Constraints

Back-end en Python avec FastAPI, contrat OpenAPI.
Client web en Next.js.
Docker d'abord : toute la stack démarre avec une commande, en local comme en CI.
Configuration par variables d'environnement, dont la taille maximale d'un fichier importé, les formats d'image et de son acceptés et la taille maximale d'un média.
Connexion par un mot de passe, en production, pour tout ce qui dépasse l'usage anonyme ; Google viendra s'y ajouter plus tard (D-159).
L'usage anonyme s'active et se désactive par la configuration, et les liens de lecture avec lui ; les objets créés sans compte sont rattachés à la session, et effacés après une durée d'inactivité de la session paramétrable.
Le premier administrateur de l'instance saisit dans l'app un code d'installation, mis dans la configuration et qui ne sert qu'une fois (D-161).
Un mock remplace Google et permet de tester hors ligne, en local et en CI. On peut activer et désactiver le mock ou l'authentification, hors production seulement : l'app refuse de démarrer en production autrement qu'avec la connexion par mot de passe. Sans authentification, un seul utilisateur de test est connecté d'office.
Hébergement dans l'Union européenne, conforme au RGPD.

### Architecture attendue

Un back-end unique expose un contrat d'API ; le client web ne parle qu'à ce contrat.
Les règles métier (planification des révisions, calcul des droits effectifs en suivant les partages, les labels et le lien entre une carte et son deck, lecture des fichiers importés) sont du code pur qui ne connaît pas le stockage, avec des tests unitaires.
Les données vivent dans une base. La première version ne garde aucun fichier : un fichier importé est lu puis supprimé. Les images et les sons, plus tard, iront dans un stockage d'objets à part, compatible S3, choisi par la configuration.
La façon de construire l'app est décrite dans `docs/architecture.md`.
La configuration est externe au code, sans aucun secret dans le dépôt.
La version qui tourne se lit dans l'image Docker, dans l'API et à l'écran ; elle vient d'une seule source.

## Success criteria

Les critères d'acceptation ci-dessous, vérifiés en production. Aucun signal d'usage n'est fixé (voir « Hypothesis to verify »).

## Règles du produit

### Decks et cartes

Une carte appartient à un seul deck. Trois types :

- recto/verso ;
- recto/verso dans les deux sens, qui donne deux cartes à réviser ;
- texte à trous, qui donne une carte à réviser par trou. Les trous s'écrivent comme dans Anki (`{{c1::…}}`), ou se créent en sélectionnant un mot. Un champ facultatif « Complément », par exemple une explication, s'affiche avec la réponse.

Le contenu d'une carte est du texte mis en forme (Markdown). Je l'écris avec une barre d'outils ou directement en Markdown, et un aperçu montre les deux faces.
La première version est en texte seul : images et sons viennent plus tard (voir Hors périmètre).
Après avoir créé un deck, j'arrive directement sur sa première carte, et je peux en ajouter plusieurs à la suite.
La page d'un deck permet de chercher dans ses cartes, de les filtrer et d'en sélectionner plusieurs pour les corriger, les déplacer, les étiqueter, les suspendre ou les supprimer. Une suppression de carte s'annule pendant un court délai. Déplacer une carte demande la gestion des deux decks.
Je modifie une carte dans une fenêtre par-dessus la page. Si je change son type, l'app me prévient que la progression repartira de zéro.

### Révision espacée

La progression est propre à chaque utilisateur et à chaque carte à réviser : deux personnes qui révisent le même deck partagé ont chacune la leur.
Chaque carte à réviser a deux intervalles : un intervalle global, qui dit quel jour elle revient, et un intervalle quotidien, qui dit quand elle revient dans la journée.
La première note du jour d'une carte nouvelle ou à échéance fait avancer l'intervalle global. Toute autre note ne touche que l'intervalle quotidien, que je peux remettre à zéro.
Une nouvelle journée de révision commence à 2 h UTC pour tout le monde (heure paramétrable).
Je choisis comment réviser :

- Révision du jour : les cartes à échéance des decks que j'ai ajoutés à mes révisions, par 20, par 50 ou toutes, les plus près d'être oubliées d'abord ; à la fin, l'app me propose d'apprendre 20 cartes nouvelles, un nombre que je peux régler ;
- Apprendre : les cartes que je ne connais pas encore, nouvelles d'abord, puis celles que j'oublie ; je choisis la taille de la session ;
- Examen : je donne une date et des decks ou des labels, et l'app répartit les cartes jusqu'à cette date ; elle m'annonce la charge par jour, puis les cartes reprennent leur rythme normal ;
- Bachoter : toutes les cartes que je choisis, tout de suite, en boucle jusqu'à ce que je les sache, sans changer mon rythme à long terme.

Si ce que je choisis de réviser présente 0 carte, l'intervalle quotidien de toutes ces cartes est remis à zéro et l'app me les propose : je peux ainsi réviser en avance.
Je peux suspendre une carte pour moi. Avec le droit de gestion, je peux aussi la suspendre ou la réactiver pour tous ceux qui ont accès au deck ; la carte affiche alors qui l'a suspendue. Une carte réactivée reprend sa progression.
Remettre ma progression à zéro ne vaut que pour moi, et pour toutes les cartes à réviser qui en découlent.
Quand je modifie le contenu d'une carte, je choisis entre une correction mineure, qui garde la progression de chacun, et un changement de sens, qui la remet à zéro pour tous. Le changement de sens est choisi par défaut, et l'app me rappelle combien de personnes repartiront de zéro avant que j'enregistre. Je peux corriger plusieurs cartes d'un coup, avec un seul enregistrement.
Je révise un deck, les cartes qui portent un label ou dont le deck le porte, ou d'un coup tous les decks que j'ai ajoutés à mes révisions.
Un deck partagé avec moi ou public n'entre dans mes révisions que si je l'y ajoute : ce n'est pas parce qu'un deck est public qu'il est dans mes révisions. Si j'ajoute un dossier, je le suis : un deck qu'on y range plus tard entre dans mes révisions, j'en suis prévenu et je peux le retirer.
Je vois le recto, je demande le verso, puis je note ma réponse : à revoir, difficile, bien, facile. Sous chaque note, je vois quand la carte reviendrait. Sur ordinateur, je révise au clavier.
Je peux annuler ma dernière note. Une carte qui entre dans une session par son deck et par un label n'y est comptée qu'une fois. À la fin, l'app me dit quand reviennent les prochaines cartes.
Si le réseau coupe pendant une session, je continue : mes notes sont gardées sur l'appareil, puis envoyées une seule fois.
Pour chaque deck, je vois combien de cartes sont nouvelles, fragiles (dernière note « à revoir », ou oubli probable) et acquises (toutes les autres).

### Partage et droits

Cinq niveaux de droits sur un deck, chacun inclut le précédent :

- lecture : voir et réviser ;
- édition : créer et modifier des cartes, renommer le deck ;
- gestion : partager et déléguer des droits, suspendre une carte pour tous, retirer les droits de niveau inférieur au sien, mettre en public ou en privé ;
- propriétaire : ajouter ou retirer des propriétaires ;
- créateur : supprimer le deck, transmettre le rôle de créateur.

Un deck, une carte et un label ont chacun un créateur, et un seul : la personne qui l'a créé, importé ou copié.
Personne ne peut lui retirer son rôle ; supprimer l'objet n'est pas lui retirer son rôle. Il ne quitte l'objet qu'en transmettant ce rôle à une autre personne, un utilisateur, jamais un label.
Le destinataire doit accepter. La demande lui dit ce que le rôle engage et sa date limite, fixée par le délai choisi dans les réglages du deck ou du label (un mois par défaut). En cas de refus ou de délai dépassé, l'app indique au créateur la personne préconisée, la suivante dans l'ordre de succession (voir la suppression de compte). Il peut la confirmer, en choisir une autre ou annuler ; sans réponse de sa part dans un délai paramétrable, le rôle est proposé automatiquement à cette personne. Tant que personne n'a accepté, le créateur garde son rôle et peut annuler la transmission.
À côté du créateur, un propriétaire ajoute autant de propriétaires qu'il veut.
Une carte n'est supprimée que par son créateur ou par le créateur de son deck.
Avant de supprimer un deck, l'app me propose de l'exporter ou de le transmettre. Je choisis ensuite entre deux suppressions, et ceux qui avaient accès au deck sont prévenus :

- différée : je n'en veux plus, mais le deck reste accessible à ceux qui y avaient accès pendant un délai paramétrable, pour qu'ils puissent le copier ; je peux annuler jusqu'à la date d'effacement ;
- immédiate : plus personne n'y a accès. Chaque personne qui y a ajouté ou modifié des cartes trouve dans sa corbeille, pendant ce même délai, un deck composé de ces seules cartes, qu'elle peut copier.

Partager, c'est donner un droit sur l'original à un utilisateur, ou à tous les utilisateurs qui portent un label : les modifications apparaissent à tous.
Pour créer un compte, je déclare avoir au moins 15 ans (âge paramétrable) ; l'écran dit pourquoi et cite l'article de loi, avec un lien ; l'app ne me demande pas ma date de naissance.
Je choisis un pseudonyme à ma première connexion. Il est unique, je peux le changer, et c'est lui que les autres voient partout. Mon adresse e-mail est obligatoire elle aussi ; mon nom et mon prénom sont facultatifs. Aucun des trois n'est montré aux autres. À l'entrée dans un groupe, l'app me demande si je veux montrer mon nom et mon prénom à ses propriétaires et à ses modérateurs ; je peux changer d'avis à tout moment, groupe par groupe.
Je désigne un utilisateur par son pseudonyme exact. Avec Google seulement, je peux aussi le désigner par son adresse e-mail exacte (D-163). Il n'y a pas d'annuaire des utilisateurs, mais l'app me propose les personnes que j'ai déjà désignées, par leur pseudonyme.
Avec Google seulement : si l'adresse n'a pas de compte, le droit reste en attente et s'active à la première connexion avec cette adresse. L'app affiche le même message dans les deux cas et n'envoie pas d'e-mail. Cette invitation a une date de péremption : passé ce délai paramétrable, elle est effacée avec l'adresse. Personne d'autre que moi ne voit l'adresse que j'ai saisie. Sans Google, une adresse est refusée, avec la même réponse pour toutes, et l'app me dit de donner un pseudonyme.
Quand je retire un droit à quelqu'un, l'app me dit s'il garde un accès par un deck ou par un label.
Je ne délègue jamais un droit supérieur au mien ; seul un propriétaire ajoute un propriétaire.
Une carte se partage seule, en lecture ou en édition, par son créateur ou par quelqu'un qui gère son deck, sans donner accès au reste du deck.
Les cartes partagées une à une avec moi forment un deck virtuel « Cartes partagées avec moi », que j'ajoute à mes révisions comme un deck.
La liste des accès d'un deck, d'une carte ou d'un label montre tous les droits et leur origine : donnés directement, ou hérités d'un deck ou d'un label.
Un deck public est visible en lecture par tout utilisateur connecté, depuis un catalogue avec recherche par nom et filtres par étiquettes publiques et par langue.
Une personne qui gère un deck ou un dossier peut créer un lien de lecture : qui a le lien lit et révise sans compte. Le lien est limité en nombre d'utilisations (une par navigateur) ou en date, et peut être révoqué ; ensuite, plus personne ne lit par ce lien. Copier le deck demande un compte.
Avant de publier, je peux écrire des étiquettes publiques (« Maths », « 2nde »…), l'app me proposant celles qui existent déjà, et indiquer la langue du deck, sans y être obligé. Tout le monde voit ces étiquettes ; elles servent à trouver le deck et ne donnent aucun droit ; l'app me prévient que le pseudonyme du créateur sera visible de tous. Si quelqu'un d'autre publie mon deck, j'en suis prévenu.
La fiche d'un deck public, qui est la page du deck, montre le nombre de cartes, la date de mise à jour et ses cartes. La liste du catalogue ne montre pas de cartes.
Quand je repasse un deck en privé, je choisis : en différé, ceux qui l'avaient ajouté ont un délai paramétrable pour le copier ; en immédiat, ils perdent l'accès tout de suite. Ils sont prévenus, et leur progression est gardée.
Je peux copier un deck ou une carte que je peux lire : la copie m'appartient, ne suit plus l'original et n'emporte pas les labels personnels de son auteur. Une carte copiée va dans un de mes decks, que je choisis, depuis le menu de la carte. Elle garde la mention de son origine et démarre sans progression.

### Notifications

L'app me prévient dans un centre de notifications. Je choisis dans mes réglages les types de notifications que je veux voir. Trois restent toujours affichés : la transmission du rôle de créateur, le retrait d'un de mes decks du catalogue et l'activation d'un suivi de classe. Je les vois dans les réglages, activés et bloqués, avec un point d'information qui dit pourquoi.
Je retrouve toutes les notifications que j'ai reçues, lues ou non, dans un historique rangé par jour, que je filtre par type. Il est gardé pendant une durée paramétrable.

### Labels : tri personnel, dossiers et groupes

« Label » est le mot de ce document. À l'écran, l'app emploie trois noms, chacun avec son icône, et rappelle en une phrase ce que fait chacun :

- étiquette : mon tri personnel sur des decks et des cartes, vu de moi seulement ;
- dossier : une étiquette que j'ai partagée, qui donne accès à ce qu'elle contient ;
- groupe : des personnes. Je le choisis à la création, et il ne devient jamais une étiquette ni un dossier.

À ne pas confondre avec l'étiquette publique, en saisie libre, qui aide à trouver un deck dans le catalogue : elle n'est pas un label et ne donne aucun droit.

Un label se pose sur une carte, un deck ou un utilisateur, mais jamais à la fois sur des objets et sur des personnes. Il a un créateur et des propriétaires, comme un deck. Seul son créateur le supprime.
Tous les droits se donnent de la même façon : tel droit, à tel utilisateur ou aux porteurs de tel label, sur tel deck, telle carte ou tel label.

Posé sur des decks et des cartes, un label est d'abord personnel : il me sert à trier, à chercher et à réviser, et personne d'autre ne le voit.
Les labels personnels que d'autres posent sur le même deck, son créateur compris, sont les leurs : ils ne changent rien pour moi. Pour poser un label personnel, il suffit de pouvoir lire l'objet.

Quand je partage un label, il devient un dossier commun : il donne accès aux decks et aux cartes qui le portent, y compris ceux qu'on y range plus tard. Il transmet au plus le droit d'édition : gérer un dossier permet de le partager, pas de gérer, de publier ou de partager seuls les decks rangés dedans. Partager un label sert uniquement à donner un accès, pas à partager un tri.
Je ne peux pas partager un label qui contient un deck ou une carte que je ne gère pas : l'app me les liste, je les retire ou je renonce.
Avant de partager un label, ou de ranger un objet dans un label partagé, l'app me dit combien de personnes et d'objets sont concernés et me demande de confirmer.
Ranger un deck ou une carte dans un label partagé demande le droit de gestion sur l'objet et au moins le droit d'édition sur le label. L'en sortir demande l'un des deux.
Quand un label n'est plus partagé, il redevient personnel : les autres perdent l'accès qu'il leur donnait, et les objets qu'ils y avaient rangés en sortent.
Une personne qui perd un accès est prévenue. Sa progression est gardée : elle la retrouve si l'accès lui est rendu.
Un label partagé s'affiche avec le pseudonyme de son créateur devant son nom, par exemple « @alice_d · Maths ».

Posé sur des utilisateurs, un label n'est jamais personnel : il fonctionne comme un groupe, et il n'y a pas de groupe à part. Ses porteurs en sont les membres.
Les propriétaires et les modérateurs du label voient ses membres ; un membre ne voit que les labels posés sur lui.
Le droit de modération d'un label permet de gérer ses membres : inviter des personnes, qui le portent dès qu'elles acceptent, et le leur retirer. Les propriétaires du label l'ont ; un propriétaire ou un modérateur peut le donner à d'autres. Un propriétaire retire la modération à n'importe qui ; un modérateur, seulement à ceux qu'il a nommés. La modération ne donne aucun droit sur les decks et les cartes.
Seuls les propriétaires et les modérateurs d'un groupe peuvent partager un deck, une carte ou un label avec lui ; en être membre ne suffit pas.
On invite une personne par son pseudonyme exact ou, avec Google seulement, par son adresse e-mail exacte (D-163). On peut en inviter plusieurs à la fois en collant une liste, avec un aperçu avant l'envoi. Si des lignes sont ignorées et que je n'ai pas vu l'aperçu, l'app me le montre avant d'envoyer. Chacun accepte ou refuse : tant qu'une personne n'a pas accepté, elle n'est pas membre, ne reçoit aucun droit du groupe et rien n'est montré d'elle. Je retrouve mes invitations en attente dans « Moi > Groupes ». Un membre peut quitter le groupe à tout moment.
À la création d'un groupe, l'app demande son nom et la liste des personnes à inviter. Depuis la page du groupe, on peut ensuite créer un lien ou un code d'invitation, limité en nombre d'utilisations, en date, ou les deux, et révocable. On choisit, en créant le lien, si les entrées demandent une validation ; si oui, un propriétaire ou un modérateur valide les demandes, une par une ou en bloc ; une demande refusée rend sa place.
On entre dans un groupe sur une seule page, par une invitation ou un code : le nom du groupe, le choix de montrer son nom, et le partage de sa progression. On y entre aussi en acceptant d'en devenir le créateur.
Un propriétaire d'un groupe qui déclare explicitement y enseigner peut suivre la progression de la classe, globalement et élève par élève. Les membres voient qui a fait cette déclaration. Les modérateurs n'ont pas accès au suivi.
Le suivi ne porte que sur les decks partagés avec ce groupe : ajouté ou non, cartes nouvelles, fragiles et acquises, date de la dernière révision. Il montre aussi l'évolution de chaque élève, semaine par semaine, depuis son entrée dans le groupe. Il ne montre jamais les notes données.
Le suivi se filtre par nom ou pseudonyme, deck ou dossier, ajout, part acquise et dernière révision ; la progression d'ensemble se recalcule sur les élèves filtrés.
La progression de chaque élève est partagée par défaut. Il en est informé à l'entrée du groupe, ou par une notification si le suivi est activé plus tard ; il peut arrêter et reprendre le partage à tout moment, et voit sa ligne telle que l'enseignant la voit. Quand il ne partage pas, rien n'est montré de lui.
Un utilisateur voit les labels posés sur lui et peut se les retirer : il perd alors les droits qu'ils lui donnaient.

### Modération et administration

Quand je vois une erreur dans une carte que je ne peux pas modifier, je la signale avec un mot depuis son menu. Les personnes qui peuvent modifier la carte le reçoivent avec mon pseudonyme, et je suis prévenu de la suite.
Un utilisateur signale un deck public depuis sa fiche ou pendant la révision, avec une catégorie (illicite, hors sujet, droit d'auteur, autre) et un texte libre.
Il suit ses signalements : il revoit ce qu'il a envoyé, l'état et la décision, et peut ajouter un commentaire à tout moment. Il est prévenu quand l'état change ou qu'un administrateur lui répond. Le créateur du deck ne sait jamais qui a signalé, sauf s'il est administrateur de l'instance : le formulaire le dit avant l'envoi.
Un administrateur de l'instance traite les signalements et peut retirer un deck du catalogue : le deck redevient privé tout de suite. Son créateur en est prévenu avec le motif et peut contester une fois ; il ne republie le deck qu'avec l'accord d'un administrateur.

### Mes données

J'exporte toutes mes données dans un format ouvert : les decks dont je suis créateur ou propriétaire, leurs cartes et leurs médias, mes labels, et ma progression sur tous les decks. L'app fabrique le fichier tout de suite et me dit ce qui n'y est pas ; elle n'en garde pas de copie.
J'exporte un deck que je peux lire au format Anki `.apkg` : cartes, images, sons, et en tags les labels que je vois (les miens et ceux qui me sont partagés).

### Usage anonyme

Sans compte, je n'utilise que mes propres decks, et ceux dont j'ai reçu un lien de lecture : je crée des decks et des cartes en texte, je les révise, je les trie avec des labels personnels, et j'importe des fichiers CSV, TSV ou Markdown.
J'importe aussi un deck Anki, en texte seul : ses images et ses sons sont ignorés et signalés dans le rapport.
Tout est gardé en base, rattaché à ma session anonyme ; aucun fichier n'est enregistré : pas d'image, pas de son, et un fichier importé est supprimé dès l'import terminé.
Sans compte, je ne vois ni le catalogue public ni les decks des autres, sauf ceux dont j'ai reçu un lien de lecture ; je ne partage rien, je ne publie rien et je ne reçois aucun droit.
Quand je me connecte, ce que la session anonyme a créé s'ajoute à mon compte, sans fusion. Si j'avais révisé la même carte des deux côtés, la progression de mon compte est gardée. Une autre session anonyme, sur un autre appareil, reste à part.
L'app m'avertit avant d'effacer une session inactive, et avant que j'atteigne le nombre maximal de cartes. Elle me dit une seule fois que vider le navigateur fait perdre mes decks.

### Import

J'importe dans un nouveau deck, dont je peux changer le nom proposé, ou dans un deck existant sur lequel j'ai au moins l'édition. Je peux ainsi importer en plusieurs fois : l'import ajoute des cartes, sans modifier celles qui sont déjà là ni toucher à une progression. Une carte identique à une carte du deck n'est pas réimportée, sauf si je le demande.
Un aperçu montre les premières cartes et les éléments invalides avant l'import. Un fichier qui n'est pas en UTF-8 est converti si l'app reconnaît son encodage, sinon refusé avec une explication.
Un fichier trop gros est refusé avec la limite réelle et une solution : le découper, ou réexporter un deck Anki sans ses médias.
Je peux télécharger un fichier d'exemple CSV ou Markdown.

- CSV ou TSV : une ligne par carte, en UTF-8 : recto, verso et labels facultatifs séparés par des espaces, qui deviennent mes labels personnels. Le séparateur (`;`, `,` ou tabulation) est détecté et proposé dans un champ que je peux modifier avant l'import. Cartes recto/verso uniquement. Le nom proposé pour un nouveau deck est celui du fichier.
  Des lignes d'en-tête facultatives, au format d'Anki (`#clé:valeur`), décrivent tout le deck : son nom, le séparateur, ses étiquettes publiques et mes étiquettes personnelles. Les étiquettes publiques sont seulement préparées : elles me sont proposées si je publie le deck. Un en-tête ne publie rien, ne partage rien et ne range rien dans un dossier partagé. Détail dans [specs/format-import.md](specs/format-import.md).
- Markdown : chaque titre `##` devient un recto, le texte qui le suit jusqu'au titre `##` suivant devient le verso, sous-titres compris. Le titre `#` donne le nom proposé pour un nouveau deck, sinon le nom du fichier. Le texte avant le premier `##` est ignoré et signalé dans le rapport.
- Anki : un fichier `.apkg`, de la version actuelle d'Anki ou d'une version plus ancienne, avec ses cartes recto/verso, dans les deux sens et à trous, leurs images et sons, et leurs tags, qui deviennent mes labels personnels. Un sous-deck Anki devient un deck à part, nommé par son chemin (`Parent::Enfant`), ou rejoint un deck existant que je choisis. Un type de note personnalisé est repris en recto/verso à partir de ses deux premiers champs, et signalé dans le rapport.

Chaque import se termine par un rapport : cartes créées, éléments refusés ou non repris, avec la raison. Je peux ouvrir chaque deck, télécharger la liste des éléments non repris ou importer un autre fichier dans le même deck.

### Apparence

Je choisis le style de l'app parmi trois : Fiche (fiche bristol), Cahier (cahier d'écolier, tableau noir en sombre) et Jeu (cartes à jouer, boutons en relief). Chaque style existe en clair et en sombre.
Par défaut, l'app suit le mode clair ou sombre de mon système ; je peux forcer le clair ou le sombre. Mes choix sont gardés sur cet appareil, avec ou sans compte. Les réglages montrent chaque style sur une vraie carte.

### Navigation et langue

L'app a quatre entrées : Réviser, Decks, Catalogue et Moi. « Decks » réunit les miens et ceux qu'on partage avec moi, avec des filtres ; chaque deck affiche son nombre de cartes. Les notifications s'ouvrent par une cloche, en haut de chaque écran.
L'app est en français ou en anglais : par défaut, elle suit la langue de mon navigateur, français s'il est en français, anglais sinon, sans jamais me localiser. Je peux changer de langue à tout moment, avec ou sans compte. Le contenu des decks n'est jamais traduit.
L'app ne suppose jamais mon genre : elle nomme les droits (Propriété, Création) plutôt que les personnes.
Je peux faire toute ma révision au clavier, et avec un lecteur d'écran.
Dans les réglages, je vois la version de l'app que j'utilise.

### Suppression de compte

Quand je supprime mon compte, il est désactivé tout de suite, et j'ai un délai paramétrable pour annuler en me reconnectant. Pendant ce délai, rien n'est effacé ni transmis ; les autres voient mon pseudonyme barré, avec « suppression en cours ».
À la fin du délai, ma progression et mes données personnelles sont effacées, et la succession commence. Les autres voient « compte supprimé », avec « succession en cours » sur les objets qui attendent un nouveau créateur.

## Critères d'acceptation

Chaque critère garde son numéro : un nouveau critère prend le suivant, un critère supprimé n'est pas remplacé. « (Plus tard) » marque un critère hors de la première version, que les tests ignorent pour l'instant. Les tests de bout en bout s'y rattachent (`.claude/skills/e2e`).

- **CA-01** · Je crée un deck et j'y ajoute une carte recto/verso ; personne d'autre ne les voit.
- **CA-02** · Je révise une carte à trous qui a un complément : il n'apparaît qu'avec la réponse. Je l'importe d'Anki ou l'exporte vers Anki : le complément est conservé.
- **CA-03** · Une carte dans les deux sens donne deux cartes à réviser, planifiées séparément ; une carte à trous en donne une par trou.
- **CA-04** · La révision me montre le recto, puis le verso à ma demande ; je note à revoir, difficile, bien ou facile.
- **CA-05** · À état égal, une carte notée « à revoir » revient avant une carte notée « difficile », elle-même avant « bien », elle-même avant « facile » ; une carte notée « bien » ou « facile » revient après un intervalle plus long que le précédent.
- **CA-06** · Je suspends une carte pour moi : elle ne m'est plus proposée, les autres la révisent toujours. Je la réactive : elle reprend sa progression. Je remets sa progression à zéro : elle redevient nouvelle, pour moi seulement.
- **CA-07** · Avec le droit de gestion, je suspends une carte pour tous : elle n'est plus proposée à aucun de ceux qui ont accès au deck. Avec le seul droit d'édition, je ne peux la suspendre que pour moi.
- **CA-08** · J'annule ma dernière note : la carte me revient, avec ses intervalles d'avant.
- **CA-09** · Je demande à réviser un deck qui présente 0 carte : l'intervalle quotidien de ses cartes est remis à zéro et elles me sont proposées, sauf les cartes suspendues.
- **CA-10** · Je choisis « Apprendre » : l'app me propose les cartes nouvelles, puis les fragiles, dans la limite de la taille choisie.
- **CA-11** · Je bachote un deck : une carte notée « à revoir » ou « difficile » revient dans la session jusqu'à « bien » ou « facile ». L'intervalle global d'une carte qui n'était pas à échéance ne change pas.
- **CA-12** · Je crée un examen avec une date : l'app m'annonce la charge par jour, et aucune carte de l'examen n'est planifiée après la date. La date passée, les cartes reprennent leur rythme normal.
- **CA-13** · Un deck public ou partagé avec moi n'apparaît dans mes révisions que si je l'y ajoute, lui ou le dossier qui le contient.
- **CA-14** · Je partage un deck en lecture avec un utilisateur : il le révise avec sa propre progression, voit mes modifications, mais ne peut rien modifier.
- **CA-15** · Je modifie une carte en « correction mineure » : la progression de chacun est gardée. Je la modifie en « changement de sens » : elle repart de zéro pour tous ceux qui la révisent, moi compris.
- **CA-16** · Je change le type d'une carte déjà créée : un message me prévient pendant l'édition que la progression repartira de zéro.
- **CA-17** · Modérateur du label « prof-maths », je lui donne le droit d'édition sur mon deck : chaque utilisateur qui le porte peut modifier les cartes ; celui à qui on le retire, ou qui se le retire, perd ce droit.
- **CA-18** · Un utilisateur qui a le droit de gestion partage le deck, sans pouvoir donner plus que son propre droit ; seul un propriétaire ajoute un propriétaire, et seul le créateur supprime le deck.
- **CA-19** · Je partage une seule carte : le destinataire la trouve dans « Cartes partagées avec moi » et la révise, sans voir le reste du deck.
- **CA-20** · J'ouvre les accès d'une carte : je vois qui y a accès directement, par son deck ou par un label.
- **CA-21** · Je supprime un deck partagé en différé : ceux qui y avaient accès sont prévenus, le voient encore avec sa date d'effacement et peuvent le copier. Passé le délai, il est effacé ; les copies restent.
- **CA-22** · Je supprime un deck partagé tout de suite : plus personne n'y a accès. Une personne qui y avait ajouté ou modifié 6 cartes trouve dans sa corbeille un deck de ces 6 cartes, et peut le copier.
- **CA-23** · Je désactive un type de notification : l'app ne me montre plus les notifications de ce type. La transmission du rôle de créateur, le retrait du catalogue et l'activation d'un suivi de classe ne se désactivent pas : leur interrupteur est activé et bloqué, et un point d'information, accessible au clavier, dit pourquoi.
- **CA-24** · J'importe deux fois le même fichier dans un deck : la seconde fois, aucune carte n'est ajoutée et le rapport signale les doublons.
- **CA-25** · Je mets un deck en public : tout utilisateur connecté le trouve dans le catalogue, peut l'ajouter à ses révisions et le copier. Je le repasse en privé : il disparaît du catalogue, les copies restent. En différé, ceux qui l'avaient ajouté y ont encore accès jusqu'à la date annoncée ; en immédiat, ils ne l'ont plus.
- **CA-26** · J'importe un fichier CSV : chaque ligne valide devient une carte, et le rapport liste les lignes refusées avec leur raison.
- **CA-27** · J'importe un second fichier dans un deck existant : ses cartes s'ajoutent aux autres, qui ne changent pas, et la progression de chacun est intacte. Sans le droit d'édition sur ce deck, l'import est refusé.
- **CA-28** · J'importe un deck Anki `.apkg` : ses cartes arrivent dans de nouveaux decks, un par sous-deck, et le rapport liste ce qui n'a pas pu être repris, images et sons compris. Le résultat est le même que le fichier soit exporté dans le format actuel d'Anki ou dans l'ancien.
- **CA-29** · Après redémarrage de l'app, mes decks, mes cartes et ma progression sont toujours là.
- **CA-30** · Je range des decks dans le label « 2nde », j'invite des utilisateurs dans le groupe « élève-2nde », puis je donne la lecture sur « 2nde » à ce groupe : ceux qui ont accepté voient ces decks. Un deck que je range plus tard dans « 2nde » leur apparaît ; un utilisateur à qui on retire « élève-2nde » ne les voit plus.
- **CA-31** · Je pose mon label personnel « à revoir » sur un deck partagé avec moi : son créateur et ses autres lecteurs ne le voient pas.
- **CA-32** · Je veux partager un label qui contient un deck que je ne gère pas : l'app refuse et me liste ce deck.
- **CA-33** · Je ne peux pas ranger dans un label partagé un deck que je ne gère pas, ni un deck quelconque si je n'ai pas le droit d'édition sur ce label.
- **CA-34** · Je donne à Hugo la gestion de mon dossier « Maths » : il le partage et modifie les cartes des decks rangés dedans, mais ne peut ni publier ces decks, ni les partager seuls, ni suspendre leurs cartes pour tous.
- **CA-35** · Je cesse de partager un label : ceux qui y avaient accès le perdent, et les decks qu'ils y avaient rangés en sortent.
- **CA-36** · Alice me partage son label « Maths » alors que j'ai le mien : je vois « Maths » et « @alice_d · Maths ».
- **CA-37** · J'ajoute un propriétaire à mon deck : il partage et ajoute des propriétaires, mais ne peut ni me retirer ni supprimer le deck.
- **CA-38** · Je suis le créateur d'un deck, d'une carte ou d'un label : personne ne peut me retirer ce rôle. Je ne le quitte qu'en le transmettant à un autre utilisateur ; il devient créateur quand il accepte. S'il refuse ou n'accepte pas dans le délai réglé, l'app m'indique la personne préconisée ; si je ne réponds pas à temps, le rôle lui est proposé automatiquement. Je garde le rôle et je peux annuler tant que personne n'a accepté.
- **CA-39** · Aucun écran ne me montre le nom ni l'adresse e-mail d'un autre utilisateur : je vois son pseudonyme. Deux exceptions : une adresse que j'ai saisie moi-même, et le nom d'un membre d'un groupe dont je suis propriétaire ou modérateur, s'il a choisi de le montrer.
- **CA-40** · Avec Google seulement : je partage un deck avec une adresse sans compte, et l'app affiche le même message qu'avec un compte. À la première connexion avec cette adresse, la personne a accès au deck. Si l'invitation est périmée, elle n'y a pas accès et l'adresse est effacée.
- **CA-41** · Je me connecte pour la première fois : sans pseudonyme, ou avec un pseudonyme déjà pris, je ne peux pas continuer ; sans nom ni prénom, je peux.
- **CA-42** · Je ne déclare pas avoir l'âge minimum : aucun compte n'est créé, et l'app ne garde rien de ce que j'ai saisi.
- **CA-43** · Je colle une liste de 28 pseudonymes dans un groupe : l'aperçu montre les personnes à inviter, les doublons et les lignes non reconnues. Je confirme : seules les lignes valides reçoivent une invitation. Avec Google seulement, la liste peut aussi contenir des adresses, sans que l'aperçu dise si elles ont un compte ; sans lui, une adresse est une ligne non reconnue.
- **CA-44** · Je change de pseudonyme : mes droits, mes decks et ma progression ne changent pas, et les autres voient le nouveau.
- **CA-45** · Je partage un deck en saisissant un pseudonyme exact : la personne y a accès, sans que je connaisse son e-mail.
- **CA-46** · Je donne le droit de modération du label « élève-2nde » à un utilisateur : il invite des utilisateurs, à qui les decks partagés avec ce label s'ouvrent dès qu'ils acceptent, et le retire à des membres, à qui ces decks se ferment ; il ne peut ni donner de droit sur ces decks, ni les modifier.
- **CA-47** · Un utilisateur qui n'a ni la propriété ni la modération d'un label ne peut pas y inviter quelqu'un, ni partager un deck avec ses porteurs.
- **CA-48** · Je perds l'accès à un deck, puis il m'est rendu : j'ai été prévenu de la perte, et je retrouve ma progression.
- **CA-49** · Je révise uniquement les cartes qui portent un label donné, ou dont le deck le porte.
- **CA-50** · Je signale un deck public ; un administrateur le retire du catalogue. Son créateur reçoit le motif, sans savoir que c'est moi, sauf s'il est administrateur, et ne peut pas le republier sans l'accord d'un administrateur.
- **CA-51** · Je retrouve mon signalement dans « Mes signalements » : mon texte, son état et la décision. J'y ajoute un commentaire : l'administrateur le voit, pas le créateur du deck, sauf s'il est administrateur.
- **CA-52** · J'exporte mes données et je retrouve mes decks, mes cartes, mes labels et ma progression dans le fichier.
- **CA-53** · J'exporte un deck au format `.apkg` : Anki l'importe avec ses cartes.
- **CA-54** · Sans compte, je crée un deck et des cartes en texte et je les révise ; le catalogue public ne m'est pas accessible ; ajouter une image m'est refusé ; j'importe un deck Anki, ses cartes arrivent sans images ni sons, et le fichier n'est pas gardé. Je me connecte : mes decks et ma progression sont sur mon compte.
- **CA-55** · Je supprime mon compte, puis je me reconnecte avant la fin du délai et j'annule : mes decks, mes droits et ma progression sont intacts.
- **CA-56** · Je supprime mon compte et le délai passe : ma progression et mes données personnelles sont effacées. Les copies de mes decks faites par d'autres restent. La succession suit CA-85 à CA-88.
- **CA-57** · J'ouvre l'app sans avoir rien choisi : elle est en français si mon navigateur est en français, en anglais sinon. Je change de langue : toute l'interface suit, mes cartes ne changent pas, et mon choix est gardé.
- **CA-58** · Je révise une session entière au clavier ; un lecteur d'écran annonce la réponse quand je la demande.
- **CA-59** · Une enseignante importe ses decks, les range dans le dossier « 2nde », crée le groupe « élève-2nde » et lui partage le dossier en lecture : chaque élève qui a accepté l'invitation retrouve les decks dans « Decks » et les ajoute à ses révisions.
- **CA-60** · J'annule une suppression différée avant la date : le deck revient avec ses droits et la progression de chacun.
- **CA-61** · Je démarre l'app en production sans authentification, avec le mock Google ou avec Google : elle refuse de démarrer et dit pourquoi. Sans aucun réglage Google, elle démarre et propose de se connecter avec un mot de passe (D-159).
- **CA-62** · Je choisis le style Cahier et le mode sombre : l'app passe au tableau noir, sans flash au rechargement, et garde ce choix. En mode Système, elle suit le changement de thème de mon système.
- **CA-63** · Je finis ma révision du jour : l'app me propose d'apprendre 20 cartes nouvelles. Si je n'ai que des cartes nouvelles, elle me le propose tout de suite. Je change ce nombre : il est repris la fois suivante.
- **CA-64** · J'ai 300 cartes à échéance et je choisis une session de 20 : les plus près d'être oubliées me sont proposées, les 280 autres restent à échéance.
- **CA-65** · J'ai ajouté un dossier à mes révisions ; on y range un nouveau deck : il entre dans mes révisions, j'en suis prévenu et je peux l'en retirer.
- **CA-66** · Je crée un lien d'invitation limité à 30 utilisations et à 7 jours : la 31e personne est refusée, et tout le monde l'est après la date ou si je révoque le lien. Si le lien est « avec validation », une personne n'entre dans le groupe qu'après l'accord d'un propriétaire ou d'un modérateur ; s'il est « sans validation », elle entre tout de suite. Une demande refusée rend sa place.
- **CA-67** · J'entre dans un groupe : l'app me demande si je montre mon nom, sans réponse cochée d'avance. Je change d'avis : les responsables de ce groupe ne voient plus que mon pseudonyme.
- **CA-68** · J'ouvre un lien de lecture sans compte : je révise le deck et ma progression est gardée dans ma session. Je ne peux ni le modifier, ni voir le catalogue. Si je veux le copier, l'app me demande de me connecter. J'y reviens avec le même navigateur : cela ne compte pas une seconde fois. Le lien révoqué ou périmé, je n'y ai plus accès. Si l'usage anonyme est désactivé, le lien ne s'ouvre pas.
- **CA-69** · Je cherche un mot dans un deck, je sélectionne trois cartes et je les supprime : elles reviennent si j'annule à temps. Une carte que je n'ai pas le droit de supprimer est gardée, avec la raison.
- **CA-70** · Je déplace une carte entre deux decks que je gère : ceux qui ont accès aux deux gardent leur progression.
- **CA-71** · Le réseau coupe pendant une session : je continue à noter. Au retour du réseau, chaque note est comptée une seule fois.
- **CA-72** · Chaque deck de mes listes affiche son nombre de cartes ; sa page dit combien sont nouvelles, fragiles et acquises pour moi.
- **CA-73** · Je publie un deck avec les étiquettes publiques « Maths » et « 2nde » : on le trouve en filtrant le catalogue sur ces deux étiquettes. Quelqu'un d'autre tape « maths » : l'app lui propose « Maths », et c'est la même étiquette. Elles ne donnent aucun droit, et mes étiquettes personnelles restent invisibles des autres.
- **CA-74** · Je corrige cinq cartes d'un coup : « changement de sens » est choisi, et l'app me dit combien de personnes repartiront de zéro. Je choisis « correction mineure » pour l'une d'elles : sa progression est gardée pour tous.
- **CA-75** · Je n'ai que la lecture d'un deck et je signale une erreur dans une carte, avec un mot : les personnes qui peuvent modifier la carte le reçoivent avec mon pseudonyme. Quand l'une d'elles le traite, j'en suis prévenu.
- **CA-76** · Je suis propriétaire d'un groupe : sans déclarer que j'y enseigne, je ne vois aucun suivi. Je le déclare : les membres en sont prévenus, et je vois la progression de ceux qui n'ont pas arrêté le partage. Un modérateur ne voit jamais le suivi, API comprise.
- **CA-77** · J'entre dans un groupe suivi : la page me dit que ma progression sera visible, et de qui. J'arrête le partage, à l'entrée ou plus tard : l'enseignant ne voit plus rien de ma progression, API comprise. Je le reprends : elle redevient visible.
- **CA-78** · Je filtre le suivi sur les élèves dont le nom ou le pseudonyme contient « a » : la liste et la progression d'ensemble ne portent que sur eux. J'ajoute le filtre « moins de 50 % acquis » : les deux filtres se combinent.
- **CA-79** · Le suivi ne montre ni les notes données par un élève, ni ses decks qui ne sont pas partagés avec le groupe, API comprise.
- **CA-80** · Je publie un deck sans étiquette publique ni langue : il est publié, et on le trouve par son nom.
- **CA-81** · Je saisis le code d'un groupe : sur la même page, je vois son nom, je choisis de montrer ou non mon nom, et j'entre. Avec un code périmé, le nom du groupe n'est pas montré.
- **CA-82** · Je crée un groupe avec son nom et une liste de personnes à inviter, sans créer de lien. Je crée ensuite un lien depuis la page du groupe.
- **CA-83** · On m'invite dans un groupe : je retrouve l'invitation dans « Moi > Groupes », même si j'ai désactivé cette notification. Tant que je n'ai pas accepté, je n'ai accès à aucun deck du groupe et l'enseignant ne voit rien de ma progression, API comprise. J'accepte : j'ai accès aux decks. Si je refuse, ou si l'invitation expire, les responsables voient « sans suite » dans les deux cas.
- **CA-84** · Je lis une notification : elle quitte la cloche et reste dans l'historique, à sa date. Je filtre l'historique par type. Si je n'ai plus accès à l'objet concerné, le texte reste lisible mais n'ouvre plus rien.
- **CA-85** · Mon compte est effacé : le rôle de créateur de chacun de mes decks est proposé au propriétaire que j'ai désigné, sinon au plus ancien propriétaire, sinon à l'utilisateur qui y a accès depuis le plus longtemps, directement ou par un label, hors lecture publique.
- **CA-86** · Pendant une succession, la personne à qui le rôle est proposé ne répond pas dans le délai, ou refuse : il est proposé à la suivante. En attendant, l'objet garde ses propriétaires et ses droits, et personne ne peut le supprimer.
- **CA-87** · Mon compte est effacé : chacun de mes labels est proposé au propriétaire que j'ai désigné, sinon au plus ancien propriétaire, puis modérateur, puis gestionnaire, puis éditeur, puis lecteur du label.
- **CA-88** · Mon compte est effacé : un deck ou un label auquel personne d'autre n'a accès est effacé. Les cartes que j'ai créées dans un deck passent au créateur de ce deck, ou sont effacées avec lui.
- **CA-89** · (Plus tard) J'importe un deck Anki avec des images et des sons : les cartes les affichent et les lisent.
- **CA-90** · (Plus tard) J'exporte mes données, ou un deck au format `.apkg` : les images et les sons y sont, et Anki les lit.
- **CA-91** · Je récupère le dépôt et je lance la commande unique de la documentation : toute l'app démarre et je crée un deck. La même commande sert en CI.
- **CA-92** · J'importe un fichier Markdown : chaque titre `##` devient un recto et le texte qui suit son verso, sous-titres compris. Le titre `#` est proposé comme nom du deck, et le texte avant le premier `##` est signalé dans le rapport.
- **CA-93** · J'importe un fichier plus gros que la limite : il est refusé, et le message donne la limite réelle. Un fichier dans un autre encodage reconnu est converti, accents compris ; s'il n'est pas reconnu, il est refusé avec une explication.
- **CA-94** · Je copie un deck que je peux lire : la copie m'appartient, mentionne son origine, démarre sans progression et ne porte pas les étiquettes personnelles de son auteur. L'original change : ma copie ne change pas.
- **CA-95** · Une carte entre dans ma session à la fois par son deck et par une étiquette : elle n'y est comptée et proposée qu'une fois.
- **CA-96** · Sans compte, l'app m'avertit avant d'effacer ma session inactive et avant que j'atteigne le nombre maximal de cartes. Elle me dit une seule fois que vider le navigateur fait perdre mes decks.
- **CA-97** · Mon deck a été retiré du catalogue : je conteste une fois, avec un message. Une seconde contestation du même retrait n'est pas possible, API comprise.
- **CA-98** · Sans être administrateur de l'instance, je ne peux ni voir les signalements des autres, ni retirer un deck du catalogue, API comprise.
- **CA-99** · Sur un téléphone de 375 px de large, je crée une carte et je révise sans défilement horizontal, et j'installe l'app sur l'écran d'accueil.
- **CA-100** · Je lis la version à trois endroits : les étiquettes de l'image Docker, l'API et « Moi > Réglages ». Pour une même construction, les trois donnent la même valeur, commit compris. Si le site et l'API ont des versions différentes, les réglages montrent les deux.
- **CA-101** · Je note une carte à 1 h 59 UTC, puis à 2 h 01 UTC : la première note compte pour la veille, la seconde pour la nouvelle journée.
- **CA-102** · Sans compte, j'ai révisé par un lien de lecture une carte que mon compte révisait déjà. Je me connecte : mon compte garde sa progression sur cette carte, et reprend celle de la session sur les autres.
- **CA-103** · J'enseigne à un groupe : je vois pour chaque élève l'évolution de ses cartes nouvelles, fragiles et acquises, semaine par semaine, depuis son entrée dans le groupe. Rien d'avant son entrée n'apparaît, ni aucune note, API comprise.
- **CA-104** · J'importe un fichier CSV avec des lignes d'en-tête : l'aperçu propose le nom du deck, le séparateur et les étiquettes lus dans le fichier, et je peux les changer. Le même fichier sans en-tête s'importe aussi. Une clé inconnue est signalée dans le rapport, sans bloquer l'import.
- **CA-105** · J'importe un fichier qui porte des étiquettes publiques : le deck reste privé, et personne d'autre que ceux qui en ont la gestion ne voit ces étiquettes, API comprise. Quand je le publie, elles me sont proposées.
- **CA-106** · J'importe un fichier dont une étiquette a le même nom qu'un de mes dossiers partagés : rien n'est rangé dans le dossier, personne n'obtient d'accès, et le rapport le signale.
