# Contribuer à Learning App

Ce guide vaut pour tout le monde, avec ou sans assistant IA. Les consignes destinées aux agents IA sont dans [AGENTS.md](AGENTS.md).

## Avant d'écrire du code

- Lis [docs/INTENT.md](docs/INTENT.md) : périmètre, contraintes, hors-périmètre et critères d'acceptation.
- Lis [docs/DECISIONS.md](docs/DECISIONS.md) : décisions (D-xx), points ouverts (Q-x) et sujets pour plus tard (P-x).
- Spec d'abord : un changement de comportement commence par une mise à jour de l'intention ou une décision, pas par le code.

## Décisions

- Toute nouvelle décision s'ajoute à `docs/DECISIONS.md` avec le prochain numéro D-xx et le statut « Proposée ».
- Une décision ne s'efface jamais : une nouvelle la remplace, et l'ancienne passe au statut « Remplacée par D-yy ».
- Chaque changement de `docs/DECISIONS.md` ajoute une ligne à son historique de versions.

## Branches et pull requests

- Crée une branche fonctionnelle depuis `dev` : `git switch dev && git pull && git switch -c <type>/<sujet>`.
- Ouvre une PR de ta branche vers `dev`. `dev` et `main` sont protégées : on n'y pousse jamais directement.
- La mise en production passe par une PR de `dev` vers `main`.
- On ne fusionne pas en local : la fusion se fait sur GitHub, après relecture.

## Commits

- En anglais, au format `type(scope): description [#ticket]`, par exemple `feat(decks): create a deck [#12]`.
- `[#ticket]` est le numéro de l'issue GitHub que le commit traite. Sans issue, on l'omet : on n'invente pas de numéro.
- Types : `feat`, `fix`, `docs`, `chore`, `refactor`, `test`.
- Un commit par lot logique.

## Tests

- Écris d'abord le test d'un critère d'acceptation, vois-le échouer, puis écris le code.
- Les règles métier (révision, droits, lecture des imports) ont des tests unitaires sans base ni stockage.
- Chaque fonctionnalité arrive avec ses tests de sécurité : pour chaque droit, un test qui montre que la personne sans ce droit est refusée par l'API, et, si des données personnelles sont en jeu, un test qui montre qu'elles ne sortent pas (par exemple : aucun e-mail dans une réponse).
- `make check` passe avant chaque commit ; `make test-stack` aussi si le changement touche Docker, la configuration ou les en-têtes ; `make test-e2e` s'il touche un écran.
- La CI relance ces commandes et `make security`. Une faille haute ou critique qui a un correctif bloque la PR : on corrige, on n'ignore pas.

## Configuration et secrets

- Tout ce qui peut varier (ports, URL, chemins, limites) passe par une variable d'environnement, avec une valeur par défaut qui marche dans `docker-compose.yml` (`${VAR:-default}`) et une ligne documentée dans `.env.example`.
- Aucun secret ni donnée personnelle dans un fichier versionné. `.env` est ignoré par git ; seul `.env.example` est versionné.
- Le dépôt est public.
