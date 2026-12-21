# AGENTS.md

Consignes pour les agents IA qui travaillent dans ce dépôt (Claude Code, Codex, Cursor, Copilot, …). Le process de contribution (branches, commits, PR, décisions, tests) est dans [CONTRIBUTING.md](CONTRIBUTING.md) et s'applique aussi aux agents.

Lis `docs/INTENT.md` avant tout travail.

## Règles pour les agents

- Ne commite et ne pousse que sur demande. Ne fusionne jamais : la fusion se fait sur GitHub, par un humain.
- Vérifie la branche avant de commiter ; ne change pas de branche sous du travail non commité.
- Ne lis, n'affiche et ne copie jamais `.env` ni `.env.*` (sauf `*.example`).
- Ne sors pas du périmètre demandé : une idée hors périmètre se signale, elle ne se code pas.

## Projet

App de flash cards multi-utilisateur : decks de cartes, révision par répétition espacée, partage de decks et de cartes avec des utilisateurs ou des labels d'utilisateurs (pas de groupes), decks publics, usage anonyme sans fichier, rôle de créateur, délégation de droits, labels servant de dossiers et de groupes (modèle ReBAC), modération, export des données, import de fichiers (CSV/TSV, Markdown), import et export de decks Anki (`.apkg`). **Sans IA**.

`docs/INTENT.md` est la référence produit : périmètre, contraintes, hors-périmètre et critères d'acceptation. Lis-le avant toute fonctionnalité. `docs/DECISIONS.md` tient les décisions (D-xx) et les points ouverts (Q-x). `lots.md` dit ce qui est livré et ce qui reste à faire.

## Commandes

Stack complète (Docker d'abord, même commande en local et en CI) :

```bash
make up              # construit et démarre, avec la version tirée de git
make check           # avant chaque commit : style, sécurité du code, types, tests, build (-j2 : plus rapide)
make test-turso      # tests de l'API sur le serveur de Turso : si le changement touche la base
make test-stack      # démarre une stack jetable (ports 18000 et 13000), la teste, la supprime
make test-e2e        # même stack, mêmes ports, dans un vrai navigateur : si le changement touche un écran
make security        # secrets, dépendances, Dockerfiles et images (Trivy)
```

API (`api/`, Python 3.14, gérée par `uv`) :

```bash
cd api
uv sync
```

```bash
make dev-api                      # API sans Docker, avec rechargement ; documentation sur /api/docs
make contract                     # après un changement de routes : contrat et types du site
make migration NAME="add decks"   # nouvelle migration, à relire
```

Web (`web/`, Node 26, `pnpm@12.29.0`) :

```bash
cd web
pnpm install
pnpm dev       # dev server
pnpm build
pnpm lint      # eslint (next core-web-vitals + typescript)
```

Tests : `pytest` (`api/tests/`, et `tests/stack/` sur la stack Docker), `node --test` (`web/**/*.test.ts`), Playwright et axe (`e2e/`, sur la stack Docker, étiquetés `@CA-xx`). Style Python : `ruff`, configuré dans `ruff.toml`, règles de sécurité comprises.

## Architecture cible

Le détail est dans `docs/specs/tad.md` : services, dossiers et ce que chacun peut importer, données, droits, sécurité, valeurs par défaut. Lis la section utile avant de coder.

- **Contrat d'API d'abord** : le back-end FastAPI expose un contrat OpenAPI ; le client Next.js ne parle qu'à ce contrat, jamais directement à la base ni au stockage.
- **Règles métier en code pur** : planification des révisions, calcul des droits effectifs et lecture des fichiers importés (CSV, Markdown, Anki) ne connaissent pas le stockage et ont des tests unitaires. Garde-les hors des routes FastAPI et de la couche de persistance.
- **Stockage** : tout va en base : SQLite, un fichier en local et Turso sur Vercel (D-141). Rien ne tourne en arrière-plan (D-142). Pas de stockage d'objets en première version : un fichier importé est lu puis supprimé (D-125). Les images et les sons arriveront avec l'API S3 (D-27).
- **Config** : uniquement par variables d'environnement, avec des valeurs par défaut dans `docker-compose.yml` (`${VAR:-default}`) et documentées dans `.env.example`.
- **Client** : web responsive, installable en PWA ; pas d'app native (D-34).
- **Auth** : Google uniquement, en prod, pour tout ce qui dépasse l'usage anonyme (activable, ses propres decks seulement, base seule, fichier importé supprimé après import, D-45) ; un mock Google doit permettre de tester hors ligne (local et CI). Le mock comme l'authentification doivent pouvoir s'activer et se désactiver.
- **Isolation** : un deck est privé par défaut ; on n'y accède que par un droit (direct, via un label que l'on porte, via un label que porte l'objet, ou lecture si public, pour les utilisateurs connectés, D-46), ou par un lien de lecture sans compte, limité et révocable (D-97).

Règles métier qui ne s'inventent pas (voir `docs/INTENT.md` et `docs/DECISIONS.md` pour le détail) :
- La progression est propre à chaque utilisateur et à chaque carte à réviser ; remettre à zéro ne vaut que pour soi ; suspendre vaut pour soi, ou pour tous ceux qui ont accès au deck avec le droit de gestion (D-59) ; un intervalle global (jours) et un intervalle quotidien (dans la journée, qui commence à 2 h UTC, D-136) ; quatre modes (Révision du jour, Apprendre, Examen, Bachoter), où seule la première note du jour d'une carte nouvelle ou à échéance fait avancer l'intervalle global (D-58) ; pas de limite de cartes par jour ; un deck public ou partagé n'entre dans mes révisions que si je l'ajoute (D-50), ou si je suis le dossier qui le contient (D-94). Une note donnée sans réseau est renvoyée et ne compte qu'une fois (D-101).
- Droits : lecture < édition < gestion < propriétaire < créateur. On ne délègue jamais plus que son propre droit. Deck, carte et label ont exactement un créateur, une personne, qu'on ne retire pas et qui ne part qu'en transmettant le rôle à un autre utilisateur ; seul lui supprime l'objet (D-21). Le destinataire d'une transmission doit accepter dans un délai réglable (un mois par défaut) ; sinon l'app indique au créateur la personne suivante dans l'ordre de succession et, sans réponse de sa part, lui propose le rôle ; le créateur garde son rôle tant que personne n'a accepté (D-38, D-67). À la suppression d'un compte, la succession ne commence qu'après un délai d'annulation (D-80). Un dossier transmet au plus l'édition à son contenu, même à qui le gère (D-70). On ne partage avec un groupe que si on en est propriétaire ou modérateur (D-68). Personne n'entre dans un groupe sans son accord : invitation à accepter, ou lien ouvert par la personne (D-116).
- Un utilisateur n'est montré aux autres que par son pseudonyme : jamais son nom ni son e-mail, ni à l'écran ni dans une réponse de l'API (D-60). Deux exceptions : l'auteur d'une invitation voit l'adresse qu'il a saisie (D-64) ; les propriétaires et modérateurs d'un groupe voient le nom d'un membre s'il l'a choisi, groupe par groupe (D-66, D-96). Suivi de classe : seulement les propriétaires qui ont déclaré enseigner au groupe ; progression partagée par défaut, que l'élève informé peut arrêter ; jamais les notes, ni un deck hors du groupe, API comprise (D-108, D-115) ; l'évolution semaine par semaine, depuis l'entrée dans le groupe (D-139). Pseudonyme unique et modifiable, e-mail obligatoire, nom et prénom facultatifs (D-63). Créer un compte demande de déclarer l'âge minimum (15 ans par défaut, paramétrable), sans date de naissance (D-89), et l'écran cite l'article de loi (D-90).
- « Label » est le terme du modèle. À l'écran, toujours Étiquette (personnel), Dossier (partagé) ou Groupe (personnes), jamais « label » (D-69). Une « étiquette publique » (catalogue) n'est pas un label : saisie libre, visible de tous, aucun droit (D-110, D-111).
- Label sur des decks et des cartes : personnel par défaut (tri, invisible des autres, simple lecture de l'objet suffit) ; une fois partagé, c'est un dossier qui donne accès à ce qu'il contient, et y ranger un objet demande la gestion de l'objet et l'édition du label. Partage refusé s'il contient un objet que l'on ne gère pas. Label sur des utilisateurs : jamais personnel, c'est un groupe ; la modération gère ses membres sans droit sur les objets (D-39).
- Modèle ReBAC : droit effectif = le plus haut des droits obtenus par un chemin de relations (utilisateur ou label porté → deck, carte ou label ; deck → ses cartes ; label → objets qui le portent), et de la lecture publique. Pas de règle d'accès, pas de plafond (D-39).
- Signalement d'un deck public : son auteur le suit et le commente ; le créateur du deck ne doit jamais pouvoir l'identifier, ni lire son texte, API comprise (D-73).
- Interface en français et en anglais : aucun texte d'interface en dur, l'API renvoie des codes que le client traduit (D-86). Langue par défaut : celle du navigateur, jamais de localisation par l'adresse IP (D-87). Les nouveaux textes ne sont plus tenus d'être neutres (D-149, remplace D-82). Chaque erreur affichée montre son code (D-150) : on passe par `useErrorText`.
- En production, l'app refuse de démarrer sans authentification ou avec le mock Google (D-85).
- Algorithme de révision : FSRS (D-12). Modifier le contenu d'une carte : « correction mineure » garde la progression de chacun, « changement de sens », choisi par défaut, la remet à zéro pour tous (D-51, D-104).
- Partager donne accès à l'original ; copier crée un objet indépendant.
- Première version en texte seul : ni image ni son pour l'instant (D-49, P-3).
- Un import se termine toujours par un rapport (créé, refusé, non repris, avec la raison). Il va dans un nouveau deck ou dans un deck existant (droit d'édition), et ne modifie jamais les cartes déjà là ni une progression (D-74).

## Web : Next.js 16

Avant de toucher `web/`, lis [web/AGENTS.md](web/AGENTS.md) : il est régénéré par `next dev` et signale que cette version de Next.js diffère de ce que les modèles connaissent.

Apparence (D-48) : trois styles (Fiche, Cahier, Jeu) en clair et en sombre, définis par les tokens `--ui-*` de `web/app/themes.css` et exposés en utilitaires Tailwind dans `web/app/globals.css` (`bg-surface`, `text-muted`, `rounded-card`, `font-head`…) et en classes `.btn`, `.field`, `.card`, `.badge`, `.paper`. Couleurs, polices et rayons passent uniquement par ces tokens, jamais en dur. Une nouvelle couleur se définit dans les six blocs de `themes.css`, une forme dans les trois blocs de style ; `themes.test.ts` vérifie les contrastes et les oublis. Les composants sont dans `web/components/ui` (bouton, champ, carte, badge, icône) ; `pnpm dev` puis `/design` les montre dans les six thèmes. Le mode sombre se cible avec `dark:`, qui suit `data-theme` sur `<html>`.

Textes d'interface dans `web/messages/` (une clé par texte, dans chaque langue). Chaque page est calculée à la demande, à cause de la CSP à nonce de `web/proxy.ts` (D-132). Tailwind 4 passe par le loader Turbopack `@tailwindcss/turbopack`. Consulte `web/node_modules/next/dist/docs/` avant d'écrire du code Next.js.
