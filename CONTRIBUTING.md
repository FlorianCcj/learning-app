# Contribuer à Learning App

Ce guide vaut pour tout le monde, avec ou sans assistant IA. Les consignes destinées aux agents IA sont dans [AGENTS.md](AGENTS.md).

## Avant d'écrire du code

- Lis [docs/prd.md](docs/prd.md) : périmètre, règles, contraintes, hors-périmètre et critères d'acceptation.
- Lis les décisions : [docs/decisions/](docs/decisions/), et D-01 à D-152 dans [les archives](assets/archives/docs/DECISIONS.md).
- Spec d'abord : une nouveauté commence par `/ztp-intent`, un bug par une issue, pas par le code. Avec ou sans agent, le parcours est celui de zero-to-prod ([AGENTS.md](AGENTS.md)).

## Décisions

- Une nouvelle décision est un fichier `docs/decisions/NNN-<sujet>.md`, sur le modèle `templates/adr.md`.
- Une décision ne s'efface jamais : une nouvelle la remplace, en citant son numéro (ADR ou D-xx).
- Le registre D-01 à D-152 est figé.

## Branches et pull requests

- Pars de `dev` à jour. Une branche par story, `feature/<id>`, ou par travail sans effet sur le produit, `chore/<id>`. `<id>` vient de `docs/stories.md` ou du bug traité.
- Ouvre une PR de ta branche vers `dev`. `dev` et `main` sont protégées : on n'y pousse jamais directement.
- La mise en production passe par une PR de `dev` vers `main`.
- On ne fusionne pas en local : la fusion se fait sur GitHub, après relecture.

## Commits

- En anglais, au format `type(scope): description [#ticket]`, par exemple `feat(decks): create a deck [#12]`.
- `[#ticket]` est le numéro de l'issue GitHub que le commit traite. Sans issue, on l'omet : on n'invente pas de numéro.
- Types : `feat`, `fix`, `docs`, `chore`, `refactor`, `test`.
- Un commit par story, précédé de celui de ses tests d'acceptation.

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
