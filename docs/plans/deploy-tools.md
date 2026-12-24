---
validated: yes
track: chore
---
# Plan — Chore deploy-tools

Branch: `chore/deploy-tools`

## Goal
Installer les outils Vercel et Turso dans le projet, sans rien installer en global, et mettre le guide de mise en ligne à jour.

## Done when
- `make deploy-tools`, sur un dépôt fraîchement cloné, installe Vercel 69.6.0 et Turso v1.0.34 sous `tools/` seulement. Relancée, elle ne télécharge rien.
- Une archive Turso dont l'empreinte diffère est refusée, et rien n'est installé.
- Après la ligne `export PATH=…` du guide, `vercel --version` et `turso --version` répondent depuis `tools/`, à la racine du dépôt. Les autres commandes du guide restent telles quelles.
- `git status` ne montre ni binaire ni `node_modules`.
- `pnpm audit` dans `tools/` et `make audit` ne remontent aucune faille haute ou critique.
- Le guide ne contient plus `npm install -g` ni `brew install`, et chaque étape n'utilise que ce que les précédentes ont donné.

## Files
- `tools/package.json`, `tools/pnpm-lock.yaml`, `tools/pnpm-workspace.yaml`
- `tools/install-turso.sh`
- `Makefile` (cible `deploy-tools`), `.gitignore`
- `docs/deployment.md`
- `docs/plans/deploy-tools.md`

## Facts checked on 2026-12-22
- Vercel : le paquet installe un binaire natif. Sa dépendance facultative `@vercel/cli-support` (secours en JavaScript) apporte 68 failles connues, dont une critique. Sans elle, l'outil démarre et l'audit est vide. pnpm 12 l'écarte avec `ignoredOptionalDependencies`, déclaré obsolète pour pnpm 13 : préférer la forme `overrides` qu'il recommande si elle donne le même résultat.
- 69.6.0 est la version essayée par le guide.
- Turso : l'outil n'est pas sur npm (le paquet `turso` est autre chose). Archives officielles : `https://github.com/tursodatabase/homebrew-tap/releases/download/v1.0.34/homebrew-tap_<Darwin|Linux>_<arm64|x86_64>.tar.gz`. Seul le fichier `turso` est à extraire. SHA-256 publiés par GitHub :
  - Darwin_arm64 : `3df48e9598d6d59c83ca5e160e2bf65d99f5aad8bae84e6639be8671217f684c` (vérifié sur l'archive)
  - Darwin_x86_64 : `ac01bbfdf5d0dcb80434d462403c0ab5147f81f017297b8afde745fd05ddde6c`
  - Linux_arm64 : `fd3440f1545999a3101de9847171111930066205a91326f9290ad54d40f1fbc8`
  - Linux_x86_64 : `b62821e664418ae5b66aa71b58d73cf88e1e1575a1730dbf78a6048eb2bb2b6b`
- Google : le client a besoin de l'adresse du site, donc du projet Vercel, que le guide ne crée qu'à l'étape suivante. Les numéros d'étape sont cités ailleurs dans le guide : les garder.
- Google, adresses et règles, d'après sa documentation : projet `https://console.cloud.google.com/projectcreate` ; app `https://console.developers.google.com/auth/branding` (« Get Started », audience « External ») ; client `https://console.developers.google.com/auth/clients`. Le secret ne s'affiche qu'une fois. Avec `openid` et `email` seulement, pas de liste de testeurs en mode « Testing ».

## Escalation check
- Code du produit : non. Migration : non. Droits : non. Contrat d'API : non. Règle métier : non.
- Dépendance d'exécution : non. Outils de la personne qui déploie, absents des images et de Vercel.

## Verification
- `sh -n` sur le script, puis `make deploy-tools` deux fois, et une fois avec une empreinte fausse.
- `vercel --version`, `turso --version`, `pnpm audit`, `make audit`.
- `make check` une fois avant le commit (`CONTRIBUTING.md`).
- Aucune connexion à un compte, aucun déploiement, aucun fichier `.env` lu. Rien hors du dépôt n'est modifié, `~/.turso` compris.

## Tasks (ordered)
1. [x] Créer `tools/` avec Vercel 69.6.0 figé, sans `@vercel/cli-support`.
2. [x] Écrire `tools/install-turso.sh` : système et processeur reconnus, version et empreintes figées, contrôle avant extraction dans `tools/bin/`.
3. [x] Ajouter `make deploy-tools` et les dossiers ignorés par git.
4. [x] Guide : installation dans le projet et ligne `export PATH`, projet Vercel créé avant le client Google, étape Google détaillée.
5. [x] Lancer la vérification et cocher les tâches.
