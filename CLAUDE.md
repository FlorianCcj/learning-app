# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Lis INTENT.md avant tout travail.

## Projet

App d'apprentissage multi-utilisateur à partir de sources personnelles (PDF, Markdown, texte collé) : lecture par sections, questions écrites par l'utilisateur, quiz par section, révision par répétition espacée. Première version **sans IA**.

`INTENT.md` est la référence produit : périmètre, contraintes, hors-périmètre et critères d'acceptation. Lis-le avant toute fonctionnalité. Le dépôt n'est pour l'instant qu'un bootstrap : une app FastAPI vide et le template `create-next-app`.

## Commandes

Stack complète (Docker d'abord, même commande en local et en CI) :

```bash
cp .env.example .env          # API_PORT, WEB_PORT
docker compose up --build
```

API (`api/`, Python 3.14, gérée par `uv`) :

```bash
cd api
uv sync
uv run fastapi dev src/learning_app_api/main.py   # dev server with reload, OpenAPI at /docs
```

Web (`web/`, Node 26, `pnpm@12.29.0`) :

```bash
cd web
pnpm install
pnpm dev       # dev server
pnpm build
pnpm lint      # eslint (next core-web-vitals + typescript)
```

Aucun framework de test ni linter Python n'est encore configuré.

## Architecture cible (d'après INTENT.md)

- **Contrat d'API d'abord** : le back-end FastAPI expose un contrat OpenAPI ; le client Next.js ne parle qu'à ce contrat, jamais directement à la base ni au stockage.
- **Règles métier en code pur** : découpage des sources, correction des quiz et planification des révisions ne connaissent pas le stockage et ont des tests unitaires. Garde-les hors des routes FastAPI et de la couche de persistance.
- **Stockage** : les données vont en base, les fichiers importés dans un stockage d'objets séparé.
- **Config** : uniquement par variables d'environnement, avec des valeurs par défaut dans `docker-compose.yml` (`${VAR:-default}`) et documentées dans `.env.example`.
- **Auth** : Google uniquement, obligatoire en prod ; un mock Google doit permettre de tester hors ligne (local et CI). Le mock comme l'authentification doivent pouvoir s'activer et se désactiver.
- **Isolation** : les sources et questions d'un utilisateur sont invisibles des autres.

Règles métier qui ne s'inventent pas (voir INTENT.md pour le détail) :
- Découpage : PDF selon ses signets, sinon N pages par section (N paramétrable dans l'app) ; Markdown selon `#` à `####` ; texte collé par paragraphes.
- Une question à choix multiple n'est réussie que si toutes les bonnes réponses, et elles seules, sont cochées. Utiliser un indice rend la question ratée.
- Une question entre en révision après son premier quiz. Les réponses aux quiz de section ne comptent pas pour la planification.

## Web : Next.js 16

@web/AGENTS.md

`web/next.config.ts` active `cacheComponents` et `partialPrefetching`, et Tailwind 4 passe par le loader Turbopack `@tailwindcss/turbopack`. Consulte `web/node_modules/next/dist/docs/` avant d'écrire du code Next.js.
