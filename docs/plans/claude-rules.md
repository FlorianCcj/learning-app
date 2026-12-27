---
validated: yes
track: chore
---
# Plan — Chore claude-rules

Branch: `chore/claude-rules`. Périmètre validé par la personne le 2026-12-26, jusqu'à la PR vers `dev`.

## Goal

Des règles Claude pour gérer correctement le front-end, le back-end, l'accès aux données et la base de données.

## Done when

- `.claude/rules/database.md` existe et porte chaque ligne du tableau « Base ». Elle se charge pour les tables et les migrations.
- `api-store.md` ne parle plus que des requêtes : ce qui concerne tables et migrations est dans `database.md`, sans perte ni doublon.
- `web.md` porte les trois ajouts. Les règles du back-end (`api.md`, `api-routes.md`, `api-services.md`, `api-domain.md`) ne changent pas.
- La zone `database` est dans le tableau « Zone rules » de `AGENTS.local.md` et de `AGENTS.md`, et le résumé de `api-store` suit.
- Chaque commande de « Comment vérifier », ajoutée ou déplacée, a été lancée : le résultat annoncé sur le code actuel, et la faute trouvée quand on l'ajoute dans une copie.

## Contenu

Même forme que les règles actuelles : en-tête `paths`, un titre, des puces courtes qui commencent par la règle en gras, puis « Comment vérifier ». En français, chaque règle avec sa raison quand elle n'est pas évidente. Moins de 45 lignes par fichier.

**Base** (`database.md`) — `paths` : `store/tables.py`, `store/migrate.py`, `store/cascade.py`, `store/migrations/**`, `api/tests/store/test_migrate.py`, avec le préfixe `**/` des autres règles.

| Règle | Ce que le code montre |
|---|---|
| Une règle qui doit toujours être vraie est aussi une contrainte de la base (unicité, un seul objet par ligne). Une `CheckConstraint` a un `name=`, sinon Alembic ne peut pas la changer | Vrai partout |
| Chaque clé étrangère dit ce qui arrive à la suppression (`ondelete`). Sinon, un commentaire dit pourquoi | Trois sans : `creator_id` de `decks`, `cards` et `labels` (D-38). Vérifier si `cards` et `labels` ont le commentaire ; ne pas toucher au code |
| Une colonne qui pointe vers une autre table a un index, ou est la première d'une clé ou d'une unicité ; sinon la PR dit pourquoi | Cinq sans, à nommer dans la règle comme existantes : `transfers.suggested_id`, `reports.deck_creator_id`, `card_deletions.user_id`, `label_items.added_by`, `shared_suspensions.suspended_by` |
| Identifiant : UUID version 7 (`default=uuid7`). Exception : `review_log.id`, choisi par le navigateur (D-101) | Vrai |
| Date : `Mapped[datetime]`, que `UtcDateTime` garde en UTC et refuse sans fuseau. Jamais `DateTime` dans `tables.py` | Vrai |
| Un secret ne se garde qu'en empreinte ou chiffré : session, mot de passe, code | À vérifier dans `tables.py` avant de l'écrire ; sinon, ne pas l'écrire et le dire |
| Un changement de table, une migration relue à la main ; une migration fusionnée ne se modifie plus ; tout le bloc « retour en arrière » (D-145) | Déplacé de `api-store.md`, tel quel |
| Une migration tourne sans clés étrangères : pour supprimer des lignes, `delete_rows` de `cascade.py` | Docstring de `cascade.py` |

**Accès aux données** (`api-store.md`) — garder : seule couche qui écrit du SQL, pas de règle métier, pas de transaction, même code sur SQLite et Turso. Ajouter :

| Règle | Ce que le code montre |
|---|---|
| Ce qui diffère entre SQLite et Turso reste dans `engine.py` | Vrai : aucun `libsql` ni `turso` ailleurs dans `store` |
| Pas de requête répétée pour chaque ligne d'une liste : une seule requête, ou `selectinload` si le code s'en sert déjà | Une exception, `delete_guests` (`accounts.py`), à nommer |
| Une liste d'identifiants dont la taille n'est pas bornée part par paquets de `IDS_PER_QUERY` (`decks.py`) | Vérifier la raison dans le code ou les décisions ; ne pas l'inventer |

**Site** (`web.md`) — ajouter :

| Règle | Ce que le code montre |
|---|---|
| Lire pendant le rendu d'une page : `personApi()` (au nom de la personne), ou `serverApi()` pour ce qui ne dépend de personne. Dans le navigateur : `browserApi`. Jamais `personApi` ni `serverApi` dans un fichier `"use client"` | Vrai |
| Une action de la personne passe par `useSend` (formulaire) ou `useAction` (bouton), directement ou par `ConfirmButton` ou `CardEditor` : un double clic n'envoie qu'une fois. L'appel est enveloppé par `attempt` ou `refused` | Vrai pour les actions ; vérifier `public-tags-field.tsx` |
| Dans le stockage du navigateur : ni secret, ni nom, ni adresse, ni contenu de carte. Seulement l'apparence, un avis déjà vu, et les notes en attente de réseau (D-101) | Vrai : `appearance.ts`, `once-notice.tsx`, `ratings.ts` |

Un fait contredit par le code au moment d'écrire : la règle suit le code, et l'écart est rapporté.

## Files

`.claude/rules/database.md` (nouveau), `.claude/rules/api-store.md`, `.claude/rules/web.md`, le tableau « Zone rules » de `AGENTS.local.md` et de `AGENTS.md` (mêmes lignes, sans relancer `install.sh`, qui réécrirait d'autres fichiers), ce plan.

## Escalation check

Code du produit : non · migration : non · droit : non · contrat d'API : non · règle métier : non · dépendance : non.

## Verification

- Chaque commande de « Comment vérifier » des trois fichiers, sur le code actuel, puis sur une copie hors du dépôt avec une faute ajoutée. Pas `make check`, `make test-turso` ni `make test-stack` : aucun code ne change, et la CI les lance.
- Les `paths` de `database.md` désignent des fichiers qui existent.
- Le contenu de `AGENTS.local.md` se retrouve tel quel dans `AGENTS.md`, comme avant.
- `git diff --stat origin/dev` ne montre que les fichiers ci-dessus.

## Tasks (ordered)

1. [x] `database.md`
2. [x] `api-store.md`
3. [x] `web.md`
4. [x] Le tableau des zones, dans les deux fichiers
5. [x] Les vérifications
