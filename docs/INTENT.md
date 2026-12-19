# Intention · Learning App · flash cards, sans IA

## Produit

Une app de révision par flash cards, pour plusieurs utilisateurs.
Je crée des decks de cartes, je les révise, et la répétition espacée me repose chaque carte au bon moment.
Je crée mes cartes à la main, je les importe depuis un fichier, ou j'importe un deck Anki.
Mes decks sont privés par défaut. Je peux partager un deck ou une carte avec un utilisateur ou avec tous les porteurs d'un label, mettre un deck en public et déléguer des droits sur ce que je gère.
Je pose des labels sur les cartes, les decks et les utilisateurs, et je m'en sers pour donner des droits en bloc.
Sans compte, je peux déjà utiliser l'app, sans enregistrer de fichier.

### Decks et cartes

Une carte appartient à un seul deck. Trois types :

- recto/verso ;
- recto/verso dans les deux sens, qui donne deux cartes à réviser ;
- texte à trous, qui donne une carte à réviser par trou. Les trous s'écrivent comme dans Anki (`{{c1::…}}`), ou se créent en sélectionnant un mot. Un champ facultatif « Complément », par exemple une explication, s'affiche avec la réponse.

Le contenu d'une carte est du texte mis en forme (Markdown). Je l'écris avec une barre d'outils ou directement en Markdown, et un aperçu montre les deux faces.
La première version est en texte seul : images et sons viennent plus tard (voir Hors périmètre).
Après avoir créé un deck, j'arrive directement sur sa première carte, et je peux en ajouter plusieurs à la suite.
Je modifie une carte dans une fenêtre par-dessus la page. Si je change son type, l'app me prévient que la progression repartira de zéro.

### Révision espacée

La progression est propre à chaque utilisateur et à chaque carte à réviser : deux personnes qui révisent le même deck partagé ont chacune la leur.
Chaque carte à réviser a deux intervalles : un intervalle global, qui dit quel jour elle revient, et un intervalle quotidien, qui dit quand elle revient dans la journée.
La première note du jour d'une carte nouvelle ou à échéance fait avancer l'intervalle global. Toute autre note ne touche que l'intervalle quotidien, que je peux remettre à zéro.
Je choisis comment réviser :

- Révision du jour : les cartes à échéance des decks que j'ai ajoutés à mes révisions ;
- Apprendre : les cartes que je ne connais pas encore, nouvelles d'abord, puis celles que j'oublie ; je choisis la taille de la session ;
- Examen : je donne une date et des decks ou des labels, et l'app répartit les cartes jusqu'à cette date ; elle m'annonce la charge par jour, puis les cartes reprennent leur rythme normal ;
- Bachoter : toutes les cartes que je choisis, tout de suite, en boucle jusqu'à ce que je les sache, sans changer mon rythme à long terme.

Si ce que je choisis de réviser présente 0 carte, l'intervalle quotidien de toutes ces cartes est remis à zéro et l'app me les propose : je peux ainsi réviser en avance.
Je peux suspendre une carte pour moi. Avec le droit de gestion, je peux aussi la suspendre ou la réactiver pour tous ceux qui ont accès au deck ; la carte affiche alors qui l'a suspendue. Une carte réactivée reprend sa progression.
Remettre ma progression à zéro ne vaut que pour moi, et pour toutes les cartes à réviser qui en découlent.
Quand je modifie le contenu d'une carte, je choisis entre une correction mineure, qui garde la progression de chacun, et un changement de sens, qui la remet à zéro pour tous. L'app me dit combien de personnes révisent la carte.
Je révise un deck, les cartes qui portent un label ou dont le deck le porte, ou d'un coup tous les decks que j'ai ajoutés à mes révisions.
Un deck partagé avec moi ou public n'entre dans mes révisions que si je l'y ajoute : ce n'est pas parce qu'un deck est public qu'il est dans mes révisions.
Je vois le recto, je demande le verso, puis je note ma réponse : à revoir, difficile, bien, facile. Sous chaque note, je vois quand la carte reviendrait. Sur ordinateur, je révise au clavier.
Je peux annuler ma dernière note. Une carte qui entre dans une session par son deck et par un label n'y est comptée qu'une fois. À la fin, l'app me dit quand reviennent les prochaines cartes.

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
Je choisis un pseudonyme à ma première connexion. Il est unique, je peux le changer, et c'est lui que les autres voient partout. Mon adresse e-mail est obligatoire elle aussi ; mon nom et mon prénom sont facultatifs. Aucun des trois n'est montré aux autres. Je peux seulement choisir de montrer mon nom et mon prénom aux propriétaires et aux modérateurs des groupes dont je suis membre.
Je désigne un utilisateur par son pseudonyme exact ou par son adresse e-mail exacte. Il n'y a pas d'annuaire des utilisateurs, mais l'app me propose les personnes que j'ai déjà désignées, par leur pseudonyme.
Si l'adresse n'a pas de compte, le droit reste en attente et s'active à la première connexion avec cette adresse. L'app affiche le même message dans les deux cas et n'envoie pas d'e-mail. Cette invitation a une date de péremption : passé ce délai paramétrable, elle est effacée avec l'adresse. Personne d'autre que moi ne voit l'adresse que j'ai saisie.
Quand je retire un droit à quelqu'un, l'app me dit s'il garde un accès par un deck ou par un label.
Je ne délègue jamais un droit supérieur au mien ; seul un propriétaire ajoute un propriétaire.
Une carte se partage seule, en lecture ou en édition, par son créateur ou par quelqu'un qui gère son deck, sans donner accès au reste du deck.
Les cartes partagées une à une avec moi forment un deck virtuel « Cartes partagées avec moi », que j'ajoute à mes révisions comme un deck.
La liste des accès d'un deck, d'une carte ou d'un label montre tous les droits et leur origine : donnés directement, ou hérités d'un deck ou d'un label.
Un deck public est visible en lecture par tout utilisateur connecté, depuis un catalogue avec recherche par nom et par labels partagés.
Avant de publier, l'app me prévient que le pseudonyme du créateur sera visible de tous. Si quelqu'un d'autre publie mon deck, j'en suis prévenu.
La fiche d'un deck public montre le nombre de cartes, la date de mise à jour et quelques cartes d'exemple.
Quand je repasse un deck en privé, je choisis : en différé, ceux qui l'avaient ajouté ont un délai paramétrable pour le copier ; en immédiat, ils perdent l'accès tout de suite. Ils sont prévenus, et leur progression est gardée.
Je peux copier un deck ou une carte que je peux lire : la copie m'appartient, ne suit plus l'original et n'emporte pas les labels personnels de son auteur. Une carte copiée va dans un de mes decks, que je choisis, depuis le menu de la carte. Elle garde la mention de son origine et démarre sans progression.

### Notifications

L'app me prévient dans un centre de notifications. Je choisis dans mes réglages les types de notifications que je veux voir. Deux restent toujours affichés : la transmission du rôle de créateur et le retrait d'un de mes decks du catalogue.

### Labels : tri personnel, dossiers et groupes

« Label » est le mot de ce document. À l'écran, l'app emploie trois noms, chacun avec son icône, et rappelle en une phrase ce que fait chacun :

- étiquette : mon tri personnel sur des decks et des cartes, vu de moi seulement ;
- dossier : une étiquette que j'ai partagée, qui donne accès à ce qu'elle contient ;
- groupe : des personnes. Je le choisis à la création, et il ne devient jamais une étiquette ni un dossier.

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
Le droit de modération d'un label permet de gérer ses membres : le poser sur des utilisateurs et le leur retirer. Les propriétaires du label l'ont ; un propriétaire ou un modérateur peut le donner à d'autres. Un propriétaire retire la modération à n'importe qui ; un modérateur, seulement à ceux qu'il a nommés. La modération ne donne aucun droit sur les decks et les cartes.
Seuls les propriétaires et les modérateurs d'un groupe peuvent partager un deck, une carte ou un label avec lui ; en être membre ne suffit pas.
On ajoute un membre par son pseudonyme exact ou son adresse e-mail exacte, ou plusieurs à la fois en collant une liste, avec un aperçu avant l'ajout. Chacun est prévenu et peut quitter le groupe.
Un utilisateur voit les labels posés sur lui et peut se les retirer : il perd alors les droits qu'ils lui donnaient.

### Modération et administration

Un utilisateur signale un deck public depuis sa fiche ou pendant la révision, avec une catégorie (illicite, hors sujet, droit d'auteur, autre) et un texte libre.
Il suit ses signalements : il revoit ce qu'il a envoyé, l'état et la décision, et peut ajouter un commentaire à tout moment. Il est prévenu quand l'état change ou qu'un administrateur lui répond. Le créateur du deck ne sait jamais qui a signalé.
Un administrateur de l'instance traite les signalements et peut retirer un deck du catalogue : le deck redevient privé tout de suite. Son créateur en est prévenu avec le motif et peut contester une fois ; il ne republie le deck qu'avec l'accord d'un administrateur.

### Mes données

J'exporte toutes mes données dans un format ouvert : les decks dont je suis créateur ou propriétaire, leurs cartes et leurs médias, mes labels, et ma progression sur tous les decks. L'app prépare le fichier en arrière-plan, me prévient quand il est prêt et me dit ce qui n'y est pas. Il est effacé après un délai paramétrable.
J'exporte un deck que je peux lire au format Anki `.apkg` : cartes, images, sons, et en tags les labels que je vois (les miens et ceux qui me sont partagés).

### Usage anonyme

Sans compte, je n'utilise que mes propres decks : je crée des decks et des cartes en texte, je les révise, je les trie avec des labels personnels, et j'importe des fichiers CSV, TSV ou Markdown.
J'importe aussi un deck Anki, en texte seul : ses images et ses sons sont ignorés et signalés dans le rapport.
Tout est gardé en base, rattaché à ma session anonyme ; aucun fichier n'est enregistré : pas d'image, pas de son, et un fichier importé est supprimé dès l'import terminé.
Sans compte, je ne vois ni le catalogue public ni les decks des autres, je ne partage rien, je ne publie rien et je ne reçois aucun droit.
Quand je me connecte, ce que la session anonyme a créé s'ajoute à mon compte, sans fusion. Une autre session anonyme, sur un autre appareil, reste à part.
L'app m'avertit avant d'effacer une session inactive, et avant que j'atteigne le nombre maximal de cartes. Elle me dit une seule fois que vider le navigateur fait perdre mes decks.

### Import

J'importe dans un nouveau deck, dont je peux changer le nom proposé, ou dans un deck existant sur lequel j'ai au moins l'édition. Je peux ainsi importer en plusieurs fois : l'import ajoute des cartes, sans modifier celles qui sont déjà là ni toucher à une progression. Une carte identique à une carte du deck n'est pas réimportée, sauf si je le demande.
Un aperçu montre les premières cartes et les éléments invalides avant l'import. Un fichier qui n'est pas en UTF-8 est converti si l'app reconnaît son encodage, sinon refusé avec une explication.
Un fichier trop gros est refusé avec la limite réelle. Un gros import continue en arrière-plan, et je suis prévenu quand il est fini.
Je peux télécharger un fichier d'exemple CSV ou Markdown.

- CSV ou TSV : une ligne par carte, sans en-tête, en UTF-8 : recto, verso et labels facultatifs séparés par des espaces, qui deviennent mes labels personnels. Le séparateur (`;`, `,` ou tabulation) est détecté et proposé dans un champ que je peux modifier avant l'import. Cartes recto/verso uniquement. Le nom proposé pour un nouveau deck est celui du fichier.
- Markdown : chaque titre `##` devient un recto, le texte qui le suit jusqu'au titre `##` suivant devient le verso, sous-titres compris. Le titre `#` donne le nom proposé pour un nouveau deck, sinon le nom du fichier. Le texte avant le premier `##` est ignoré et signalé dans le rapport.
- Anki : un fichier `.apkg`, de la version actuelle d'Anki ou d'une version plus ancienne, avec ses cartes recto/verso, dans les deux sens et à trous, leurs images et sons, et leurs tags, qui deviennent mes labels personnels. Un sous-deck Anki devient un deck à part, nommé par son chemin (`Parent::Enfant`), ou rejoint un deck existant que je choisis. Un type de note personnalisé est repris en recto/verso à partir de ses deux premiers champs, et signalé dans le rapport.

Chaque import se termine par un rapport : cartes créées, éléments refusés ou non repris, avec la raison. Je peux ouvrir chaque deck, télécharger la liste des éléments non repris ou importer un autre fichier dans le même deck.

### Apparence

Je choisis le style de l'app parmi trois : Fiche (fiche bristol), Cahier (cahier d'écolier, tableau noir en sombre) et Jeu (cartes à jouer, boutons en relief). Chaque style existe en clair et en sombre.
Par défaut, l'app suit le mode clair ou sombre de mon système ; je peux forcer le clair ou le sombre. Mes choix sont gardés sur cet appareil, avec ou sans compte. Les réglages montrent chaque style sur une vraie carte.

### Navigation et langue

L'app a cinq entrées : Réviser, Mes decks, Partagé, Catalogue et Moi. Les notifications s'ouvrent par une cloche, en haut de chaque écran.
L'app est en français ou en anglais : par défaut, elle suit la langue de mon navigateur, français s'il est en français, anglais sinon, sans jamais me localiser. Je peux changer de langue à tout moment, avec ou sans compte. Le contenu des decks n'est jamais traduit.
L'app ne suppose jamais mon genre : elle nomme les droits (Propriété, Création) plutôt que les personnes.
Je peux faire toute ma révision au clavier, et avec un lecteur d'écran.

### Suppression de compte

Quand je supprime mon compte, il est désactivé tout de suite, et j'ai un délai paramétrable pour annuler en me reconnectant. Pendant ce délai, rien n'est effacé ni transmis ; les autres voient mon pseudonyme barré, avec « suppression en cours ».
À la fin du délai, ma progression et mes données personnelles sont effacées, et la succession commence. Les autres voient « compte supprimé », avec « succession en cours » sur les objets qui attendent un nouveau créateur.

## Architecture

Un back-end unique expose un contrat d'API ; le client web ne parle qu'à ce contrat.
Les règles métier (planification des révisions, calcul des droits effectifs en suivant les partages, les labels et le lien entre une carte et son deck, lecture des fichiers importés) sont du code pur qui ne connaît pas le stockage, avec des tests unitaires.
Les données vivent dans une base ; les images, les sons et les fichiers importés dans un stockage d'objets à part, compatible S3, choisi par la configuration.
La configuration est externe au code, sans aucun secret dans le dépôt.

## Contraintes

Back-end en Python avec FastAPI, contrat OpenAPI.
Client web en Next.js.
Docker d'abord : toute la stack démarre avec une commande, en local comme en CI.
Configuration par variables d'environnement, dont la taille maximale d'un fichier importé, les formats d'image et de son acceptés et la taille maximale d'un média.
Connexion uniquement par Google, en production, pour tout ce qui dépasse l'usage anonyme.
L'usage anonyme s'active et se désactive par la configuration ; les objets créés sans compte sont rattachés à la session, et effacés après une durée d'inactivité de la session paramétrable.
Les administrateurs de l'instance sont désignés par la configuration.
Un mock remplace Google et permet de tester hors ligne, en local et en CI. On peut activer et désactiver le mock ou l'authentification, hors production seulement : l'app refuse de démarrer en production sans l'authentification Google. Sans authentification, un seul utilisateur de test est connecté d'office.
Hébergement dans l'Union européenne, conforme au RGPD.

## Hors périmètre

Pas d'IA : ni génération de cartes, ni tuteur.
Pas d'app mobile native : le site est responsive et installable en PWA.
Pas de synchronisation avec Anki ou AnkiWeb ; la progression n'est ni reprise d'Anki, ni exportée vers Anki.
Pas de fichier enregistré pour un usage anonyme.
Pas de sous-decks.
Pas encore d'indices sur les cartes : à traiter plus tard.
Pas encore d'images ni de sons : la première version est en texte seul. D'ici là, l'import Anki les ignore et les signale dans le rapport, et les exports n'en contiennent pas. Ce que ce document dit des images, des sons et des médias s'appliquera quand ils seront ajoutés.
Pas de paiement.
Plus de sources PDF découpées en sections ni de quiz à choix : la version précédente de cette intention est abandonnée (voir `DECISIONS.md`, D-01).

## Critères d'acceptation

- Je crée un deck et j'y ajoute une carte recto/verso ; personne d'autre ne les voit.
- Je révise une carte à trous qui a un complément : il n'apparaît qu'avec la réponse. Je l'importe d'Anki ou l'exporte vers Anki : le complément est conservé.
- Une carte dans les deux sens donne deux cartes à réviser, planifiées séparément ; une carte à trous en donne une par trou.
- La révision me montre le recto, puis le verso à ma demande ; je note à revoir, difficile, bien ou facile.
- À état égal, une carte notée « à revoir » revient avant une carte notée « difficile », elle-même avant « bien », elle-même avant « facile » ; une carte notée « bien » ou « facile » revient après un intervalle plus long que le précédent.
- Je suspends une carte pour moi : elle ne m'est plus proposée, les autres la révisent toujours. Je la réactive : elle reprend sa progression. Je remets son suivi à zéro : elle redevient nouvelle, pour moi seulement.
- Avec le droit de gestion, je suspends une carte pour tous : elle n'est plus proposée à aucun de ceux qui ont accès au deck. Avec le seul droit d'édition, je ne peux la suspendre que pour moi.
- J'annule ma dernière note : la carte me revient, avec ses intervalles d'avant.
- Je demande à réviser un deck qui présente 0 carte : l'intervalle quotidien de ses cartes est remis à zéro et elles me sont proposées, sauf les cartes suspendues.
- Je choisis « Apprendre » : l'app me propose les cartes nouvelles, puis les fragiles, dans la limite de la taille choisie.
- Je bachote un deck : une carte notée « à revoir » ou « difficile » revient dans la session jusqu'à « bien » ou « facile ». L'intervalle global d'une carte qui n'était pas à échéance ne change pas.
- Je crée un examen avec une date : l'app m'annonce la charge par jour, et aucune carte de l'examen n'est planifiée après la date. La date passée, les cartes reprennent leur rythme normal.
- Un deck public ou partagé avec moi n'apparaît dans mes révisions que si je l'y ajoute.
- Je partage un deck en lecture avec un utilisateur : il le révise avec sa propre progression, voit mes modifications, mais ne peut rien modifier.
- Je modifie une carte en « correction mineure » : la progression de chacun est gardée. Je la modifie en « changement de sens » : elle repart de zéro pour tous ceux qui la révisent, moi compris.
- Je change le type d'une carte déjà créée : un message me prévient pendant l'édition que la progression repartira de zéro.
- Modérateur du label « prof-maths », je lui donne le droit d'édition sur mon deck : chaque utilisateur qui le porte peut modifier les cartes ; celui à qui on le retire, ou qui se le retire, perd ce droit.
- Un utilisateur qui a le droit de gestion partage le deck, sans pouvoir donner plus que son propre droit ; seul un propriétaire ajoute un propriétaire, et seul le créateur supprime le deck.
- Je partage une seule carte : le destinataire la trouve dans « Cartes partagées avec moi » et la révise, sans voir le reste du deck.
- J'ouvre les accès d'une carte : je vois qui y a accès directement, par son deck ou par un label.
- Je supprime un deck partagé en différé : ceux qui y avaient accès sont prévenus, le voient encore avec sa date d'effacement et peuvent le copier. Passé le délai, il est effacé ; les copies restent.
- Je supprime un deck partagé tout de suite : plus personne n'y a accès. Une personne qui y avait ajouté ou modifié 6 cartes trouve dans sa corbeille un deck de ces 6 cartes, et peut le copier.
- Je désactive un type de notification : l'app ne me montre plus les notifications de ce type. La transmission du rôle de créateur et le retrait du catalogue ne se désactivent pas.
- J'importe deux fois le même fichier dans un deck : la seconde fois, aucune carte n'est ajoutée et le rapport signale les doublons.
- Je mets un deck en public : tout utilisateur connecté le trouve dans le catalogue, peut l'ajouter à ses révisions et le copier. Je le repasse en privé : il disparaît du catalogue, les copies restent. En différé, ceux qui l'avaient ajouté y ont encore accès jusqu'à la date annoncée ; en immédiat, ils ne l'ont plus.
- J'importe un fichier CSV : chaque ligne valide devient une carte, et le rapport liste les lignes refusées avec leur raison.
- J'importe un second fichier dans un deck existant : ses cartes s'ajoutent aux autres, qui ne changent pas, et la progression de chacun est intacte. Sans le droit d'édition sur ce deck, l'import est refusé.
- J'importe un deck Anki `.apkg` : ses cartes, avec images et sons, arrivent dans de nouveaux decks, un par sous-deck, et le rapport liste ce qui n'a pas pu être repris. Le résultat est le même que le fichier soit exporté dans le format actuel d'Anki ou dans l'ancien.
- Après redémarrage de l'app, mes decks, mes cartes et ma progression sont toujours là.
- Je range des decks dans le label « 2nde », je pose le label « élève-2nde » sur des utilisateurs, puis je donne la lecture sur « 2nde » aux porteurs de « élève-2nde » : ces utilisateurs voient ces decks. Un deck que je range plus tard dans « 2nde » leur apparaît ; un utilisateur à qui on retire « élève-2nde » ne les voit plus.
- Je pose mon label personnel « à revoir » sur un deck partagé avec moi : son créateur et ses autres lecteurs ne le voient pas.
- Je veux partager un label qui contient un deck que je ne gère pas : l'app refuse et me liste ce deck.
- Je ne peux pas ranger dans un label partagé un deck que je ne gère pas, ni un deck quelconque si je n'ai pas le droit d'édition sur ce label.
- Je donne à Hugo la gestion de mon dossier « Maths » : il le partage et modifie les cartes des decks rangés dedans, mais ne peut ni publier ces decks, ni les partager seuls, ni suspendre leurs cartes pour tous.
- Je cesse de partager un label : ceux qui y avaient accès le perdent, et les decks qu'ils y avaient rangés en sortent.
- Alice me partage son label « Maths » alors que j'ai le mien : je vois « Maths » et « @alice_d · Maths ».
- J'ajoute un propriétaire à mon deck : il partage et ajoute des propriétaires, mais ne peut ni me retirer ni supprimer le deck.
- Je suis le créateur d'un deck, d'une carte ou d'un label : personne ne peut me retirer ce rôle. Je ne le quitte qu'en le transmettant à un autre utilisateur ; il devient créateur quand il accepte. S'il refuse ou n'accepte pas dans le délai réglé, l'app m'indique la personne préconisée ; si je ne réponds pas à temps, le rôle lui est proposé automatiquement. Je garde le rôle et je peux annuler tant que personne n'a accepté.
- Aucun écran ne me montre le nom ni l'adresse e-mail d'un autre utilisateur : je vois son pseudonyme. Deux exceptions : une adresse que j'ai saisie moi-même, et le nom d'un membre d'un groupe dont je suis propriétaire ou modérateur, s'il a choisi de le montrer.
- Je partage un deck avec une adresse sans compte : l'app affiche le même message qu'avec un compte. À la première connexion avec cette adresse, la personne a accès au deck. Si l'invitation est périmée, elle n'y a pas accès et l'adresse est effacée.
- Je me connecte pour la première fois : sans pseudonyme, ou avec un pseudonyme déjà pris, je ne peux pas continuer ; sans nom ni prénom, je peux.
- Je ne déclare pas avoir l'âge minimum : aucun compte n'est créé, et l'app ne garde rien de mon compte Google.
- Je colle une liste de 28 pseudonymes et adresses dans un groupe : l'aperçu montre les personnes à ajouter, les doublons et les lignes non reconnues, sans dire si une adresse a un compte. Je confirme : seules les lignes valides sont ajoutées.
- Je change de pseudonyme : mes droits, mes decks et ma progression ne changent pas, et les autres voient le nouveau.
- Je partage un deck en saisissant un pseudonyme exact : la personne y a accès, sans que je connaisse son e-mail.
- Je donne le droit de modération du label « élève-2nde » à un utilisateur : il pose ce label sur des utilisateurs et le leur retire, ce qui leur ouvre ou leur ferme les decks partagés avec ce label ; il ne peut ni donner de droit sur ces decks, ni les modifier.
- Un utilisateur qui n'a ni la propriété ni la modération d'un label ne peut pas le poser sur un autre utilisateur, ni partager un deck avec ses porteurs.
- Je perds l'accès à un deck, puis il m'est rendu : j'ai été prévenu de la perte, et je retrouve ma progression.
- Je révise uniquement les cartes qui portent un label donné, ou dont le deck le porte.
- Je signale un deck public ; un administrateur le retire du catalogue. Son créateur reçoit le motif, sans savoir que c'est moi, et ne peut pas le republier sans l'accord d'un administrateur.
- Je retrouve mon signalement dans « Mes signalements » : mon texte, son état et la décision. J'y ajoute un commentaire : l'administrateur le voit, pas le créateur du deck.
- J'exporte mes données et je retrouve mes decks, mes cartes, mes médias, mes labels et ma progression dans le fichier.
- J'exporte un deck au format `.apkg` : Anki l'importe avec ses cartes, ses images et ses sons.
- Sans compte, je crée un deck et des cartes en texte et je les révise ; le catalogue public ne m'est pas accessible ; ajouter une image m'est refusé ; j'importe un deck Anki, ses cartes arrivent sans images ni sons, et le fichier n'est pas gardé. Je me connecte : mes decks et ma progression sont sur mon compte.
- Je supprime mon compte, puis je me reconnecte avant la fin du délai et j'annule : mes decks, mes droits et ma progression sont intacts.
- Je supprime mon compte et le délai passe : ma progression est effacée. Pour chaque deck dont je suis le créateur, le rôle passe au propriétaire que je désigne, sinon au plus ancien propriétaire, sinon à l'utilisateur qui y a accès depuis le plus longtemps, directement ou par un label, hors lecture publique. Chaque personne doit accepter dans le délai réglé, sinon le rôle passe à la suivante ; pendant l'attente, l'objet garde ses propriétaires et ses droits, et personne ne peut le supprimer. Pour chaque label, il passe au propriétaire que je désigne, sinon au plus ancien propriétaire, puis modérateur, puis gestionnaire, puis éditeur, puis lecteur du label. Un deck ou un label auquel personne d'autre n'a accès est effacé. Mes cartes suivent leur deck : elles passent à son créateur, ou sont effacées avec lui. Les copies faites par d'autres restent.
- J'ouvre l'app sans avoir rien choisi : elle est en français si mon navigateur est en français, en anglais sinon. Je change de langue : toute l'interface suit, mes cartes ne changent pas, et mon choix est gardé.
- Je révise une session entière au clavier ; un lecteur d'écran annonce la réponse quand je la demande.
- Une enseignante importe ses decks, les range dans le dossier « 2nde », crée le groupe « élève-2nde » et lui partage le dossier en lecture : chaque élève retrouve les decks dans « Partagé » et les ajoute à ses révisions.
- J'annule une suppression différée avant la date : le deck revient avec ses droits et la progression de chacun.
- Je démarre l'app en production sans authentification, ou avec le mock Google : elle refuse de démarrer et dit pourquoi.
- Je choisis le style Cahier et le mode sombre : l'app passe au tableau noir, sans flash au rechargement, et garde ce choix. En mode Système, elle suit le changement de thème de mon système.
