# Learning App

App de flash cards : des decks de cartes, une révision par répétition espacée, et le partage avec des personnes ou des groupes. Sans IA.

Pour l'instant, on crée des decks et leurs cartes, sans compte, et on les révise. La suite est dans [docs/stories.md](docs/stories.md).

## Lancer l'app

Il faut Docker et `make`.

```bash
make up
```

- Site : http://localhost:3000
- API : http://localhost:3000/api, et son contrat sur http://localhost:8000/api/docs

Pour changer les ports, copier `.env.example` en `.env`. Sans `make`, `docker compose up --build` marche aussi ; la version affichée est alors « dev ».

## Vérifier

| Commande | Ce qu'elle fait | Il faut |
|----------|-----------------|---------|
| `make install` | Installe les dépendances, et le navigateur des tests (Chromium) | `uv`, Node 26, `pnpm` |
| `make check` | Style, règles de sécurité du code, types, tests, build du site | `make install` |
| `make test-turso` | Relance les tests de l'API sur le serveur de base de données de Turso | Docker |
| `make test-stack` | Démarre la stack Docker, la teste (réponses, en-têtes, conteneurs sans root, version), la supprime | Docker |
| `make test-e2e` | Démarre l'app comme `make up`, s'en sert dans un vrai navigateur, sur ordinateur et sur téléphone, puis la supprime | Docker, `make install` |
| `make security` | Cherche secrets et failles connues : dépendances, Dockerfiles, images | Docker, [Trivy](https://trivy.dev) |

La CI lance les mêmes commandes sur chaque PR, et chaque lundi.

## Quelle version tourne ?

Elle vient de git (tag, commit, « dirty » si du code n'est pas commité) et se lit à trois endroits :

- en bas du site ;
- dans l'API : `curl localhost:8000/api/version` ;
- dans l'image : `docker image ls learning-app-api`, ou ses étiquettes `org.opencontainers.image.*`.

## Documentation

| Fichier | Contenu |
|---------|---------|
| [docs/prd.md](docs/prd.md) | Ce que l'app doit faire, et ses critères d'acceptation |
| [docs/stories.md](docs/stories.md) | Ce qui est livré, ce qui vient |
| [docs/architecture.md](docs/architecture.md) | Comment l'app est construite |
| [docs/design-system.md](docs/design-system.md) | Styles, tokens et composants |
| [docs/decisions/](docs/decisions/) | Décisions ; D-01 à D-152 sont dans [les archives](assets/archives/docs/DECISIONS.md) |
| [docs/specs/format-import.md](docs/specs/format-import.md) | Le format des fichiers CSV à importer |
| [docs/deployment.md](docs/deployment.md) | Mettre en ligne sur Vercel et Turso, vérifier, revenir en arrière |
| [docs/storyboards.html](docs/storyboards.html) | Les écrans, cas par cas (à ouvrir dans un navigateur) |
| [docs/foundation.md](docs/foundation.md) | Contrôles de base du projet, avec leur résultat |
| [assets/archives/](assets/archives/README.md) | Fichiers de l'ancienne méthode |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Branches, commits, PR, tests |
| [AGENTS.md](AGENTS.md) | Consignes pour les agents IA |
