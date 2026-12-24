---
validated: yes
track: chore
---
# Plan — Chore vercel-env

Branch: `chore/vercel-env`. Validé par la personne le 2026-12-24, avec un modèle `.env.vercel.example` documenté.

## Goal

Un script bash qui enregistre dans Vercel les variables de production, depuis un fichier local.

## Done when

- `.env.vercel.example`, à la racine et versionné, documente les 7 variables de l'étape 4 du guide : à quoi elle sert, d'où vient la valeur, obligatoire ou non, secret ou non. Aucune vraie valeur ; `CLIENT_IP_HEADER` est déjà remplie.
- `./tools/vercel-env.sh --check` contrôle `.env.vercel` et n'appelle jamais Vercel. Sans option, il contrôle, puis enregistre.
- Chaque cas de « Verification » donne le résultat attendu, sous le bash 3.2 de macOS et sous un bash récent.
- L'étape 4 du guide passe par le script. Les commandes d'avant restent, en second choix.
- `git check-ignore .env.vercel` répond, et `.env.vercel.example` n'est pas ignoré.

## Décisions

| Sujet | Choix |
|---|---|
| Lecture du fichier | Ligne par ligne, **jamais `source`** : un fichier de variables ne s'exécute pas. Commentaires, lignes vides, guillemets autour de la valeur et fins de ligne Windows acceptés. Un nom en double est refusé |
| Noms acceptés | Les 7 variables, rien d'autre. `APP_ENV`, `AUTH_MODE`, les ports et le reste sont refusés, avec la raison : un `.env` de développement ne part pas en production |
| Contrôles | Ceux de `config.py` : `PUBLIC_URL` en `https://`, pas sur cette machine ; `DATABASE_URL` en `libsql://` ; secrets de 32 caractères au moins, différents, qui ne commencent pas par `local-only` ; `INSTALL_CODE` de 200 au plus. Toutes les erreurs d'un coup, et rien n'est envoyé s'il y en a une |
| `SESSION_SECRET`, `CRON_SECRET` vides | Créés par `openssl rand -hex 32`, sauf s'ils sont déjà dans Vercel : alors ils restent, même avec `--replace`. Changer `SESSION_SECRET` rend les codes de secours illisibles (D-165) |
| `INSTALL_CODE` vide | Pas envoyé, et le script dit que personne ne pourra devenir administrateur. Jamais créé par le script : il faudrait l'afficher |
| Déjà dans Vercel | Pas remplacée, et dit. `--replace` la remplace ; pour un `SESSION_SECRET` rempli, le script prévient et demande de taper son nom |
| Envoi | `vercel env set --file -`, valeurs par l'entrée standard : ni dans les arguments, ni dans un fichier temporaire. Une demande pour les secrets, une pour le reste. Environnement `production` seulement |
| Affichage | Les noms, jamais une valeur, même dans une erreur. `set -x` hérité est coupé |
| Refus | Projet pas relié (`.vercel/project.json`), outil absent (`make deploy-tools`), liste de Vercel illisible : arrêt, rien n'est envoyé |

## Files

`tools/vercel-env.sh`, `.env.vercel.example`, `.gitignore`, `docs/deployment.md` (étapes 4 et 8), `CONTRIBUTING.md` (la ligne sur `.env.example`), ce plan.

## Escalation check

Code du produit : non · migration : non · droit : non · contrat d'API : non · règle métier : non · dépendance : non.

## Verification

Avec un faux `vercel` hors du dépôt, qui note ce qu'il reçoit, et des valeurs inventées. Le vrai Vercel n'est jamais appelé avec un compte : pas de `login`, `link` ni `env` réel.

| Cas | Attendu |
|---|---|
| Fichier bon, `--check` | 0, aucun appel à Vercel |
| Fichier bon | Les 7 variables reçues, bon type, `production`, valeurs intactes |
| Chaque contrôle, un à la fois | Refus, code non nul, aucun appel |
| Secrets vides, déjà dans Vercel ou non | Créés ou laissés, même avec `--replace` |
| Déjà dans Vercel, avec et sans `--replace` | Remplacée ou laissée |
| Ligne `X=$(touch fichier)` | Rien ne s'exécute |
| Toutes les sorties | Aucune valeur du fichier n'y paraît |

Puis `bash -n`, les liens du guide, et `uv run --project api pytest -c api/pyproject.toml api/tests/test_config.py`. Pas de suite complète : aucun code du produit ne change.

**À dire comme non vérifié** : un vrai compte Vercel.

## Tasks (ordered)

1. [x] Le modèle et `.gitignore`
2. [x] Le script
3. [x] Les cas de vérification
4. [x] Le guide et `CONTRIBUTING.md`
