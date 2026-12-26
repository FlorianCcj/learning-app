# Review — Story s56-fix-undo-last-card

> Revue en contexte neuf. Chaque constat est classé : critical / major / minor.
> Diff relu : `git diff origin/dev...feature/s56-fix-undo-last-card` (`26ca39f` à `70ddc76`)

Review status: complete
Reviewed head: 70ddc760da33f5c8b0edff29fad060525e31a6fd
Review scope: story

## Fix history

| Attempt | Trigger | Before | After | Status | Duration / evidence |
| --- | --- | --- | --- | --- | --- |

Critical fixes used: 0 / 2
Major fixes used: 0 / 1
Fix action: none

## Conformité au plan
- [x] Tâches 1 et 2 présentes, rien de plus. Sans les espaces, le diff du site fait une dizaine de lignes.
- [x] Interdits respectés : seuls `page.tsx` et `card-list.tsx` changent dans le produit ; ni API, ni `/shared-cards`, ni `web/messages/` ; `run`, `undo`, `dropFailedUndo` et la minuterie sont identiques ; les tests de s55 aussi.
- [x] « Le point sur lequel tout repose » : `CardList` est rendu sans `key` ni condition, et la zone `role="status"` garde sa place dans le composant avant et après. Lu dans le code, confirmé par le test.
- [x] Faits vérifiés du plan : relus dans le code de `26ca39f`, aucun n'est contredit. Le ticket dit la même chose que l'issue #128, dont la date de révision n'a pas changé.

## Anti-hallucination
- [x] Aucune fonction, aucun import ni aucune clé de texte n'est ajouté au site. Le test importe `createCards`, `expect` et `test` de `e2e/tests/app.ts`, qui existent ; `undo_seconds` est bien rendu par `api/src/learning_app_api/routes/selection.py:90`.
- [x] Le code fait ce qu'il annonce : `if (empty && !last) return null` est placé après tous les hooks.

## Règles
- [x] `AGENTS.md` et `.claude/rules/web.md` : aucun texte en dur, aucune couleur, aucun composant nouveau.
- [x] `docs/review-rules.md` : absent, rien à appliquer.
- [x] Décisions : conforme à D-100 (« une suppression s'annule pendant un court délai »). Aucune contredite.
- [x] Outils : Playwright seulement, celui du profil.

## Tests
`ztp-gate` n'est pas installé : contrôles faits à la main, avec `git diff`.

- [x] `docs/verif/` ne contient que sa fiche.
- [x] Fiche à jour, prise comme preuve : l'arbre `b3527ed` est identique à HEAD hors de `docs/`, codes de sortie à 0. Repris sans relancer : `make check` (API 1012, site 71, types, build).
- [x] Gel tenu : `undo-deletion-last-card.spec.ts` est identique à `7c23a87`. `aeec0f0` ne change que le verdict de la fiche des tests.
- [x] 1 test pour 1 critère, 1 sur 25. Il attend « Aucune carte » avant de chercher le bouton, donc il ne passe pas pendant l'instant où l'ancien code le montrait encore.
- [x] Neutralisation : sans carte, `CardList` ne rend rien, même après une suppression. **2 rouges sur 2** (bureau et téléphone), ligne 21, « 1 carte supprimée. » introuvable. Faite dans une copie hors du dépôt : le worktree n'a jamais été modifié (`git diff --exit-code` : 0).
- [x] Aucun test rendu inutile : ceux de s55 gardent toujours une carte et couvrent autre chose.

## Ce que j'ai lancé
Sans Docker, dans une copie hors du dépôt : API en mode `mock` sur 8056, build de production du site sur 3056, `localhost` seulement, base jetable, Chromium. Serveurs arrêtés, copie supprimée.

| Essai sur le code du commit | Résultat |
|---|---|
| Specs `undo-deletion-last-card`, `undo-deletion`, `undo-deletion-meanwhile`, `selection`, `cards`, `shared-cards` | 32 réussis sur 32, bureau et téléphone |
| Types de `e2e/` (`tsc --noEmit`) | 0 erreur |
| Une recherche en cours, seule carte supprimée puis remise | La carte revient, la recherche est gardée |
| Deux cartes supprimées l'une après l'autre, jusqu'à zéro | Le bouton annule la dernière, comme dans un deck qui garde des cartes |
| Annuler avant que la page soit recalculée (réponse ralentie) | La carte est là, « 1 carte remise. » |
| Supprimer la seule carte, puis en ajouter une autre | Aucun ancien message au retour sur le deck |
| Annulation qui échoue sur un deck vide, en 1280 et 320 px, styles Fiche, Cahier et Jeu, clair et sombre | Message, bouton et erreur lisibles ; axe sans défaut, pas de défilement horizontal |

**Repris de la fiche, non rejoué** : deck vide ouvert directement identique à `dev` (HTML et pixels), toutes les cartes supprimées en une fois puis remises, seule carte déplacée, anglais, clavier. J'ai lu le script et sa sortie, et regardé une de ses captures.

## Régressions
- [x] `/shared-cards` : le composant n'y est rendu que s'il y a des cartes, rien ne change. Ses specs passent.
- [x] Deck vide : `CardList` rend `null`, donc aucun bloc ni espace en plus.
- [x] « 1 carte déplacée. » reste affiché quand la seule carte part : voulu par le plan, et identique à un deck qui garde des cartes.

## Constats
- N1 — minor — `e2e/tests/undo-deletion.spec.ts:9-10`, `e2e/tests/undo-deletion-meanwhile.spec.ts:10` — Leurs commentaires disent qu'un deck vide « n'affiche plus la liste, ni son bouton ». C'est faux depuis ce correctif, pour le bouton. Le plan interdisait d'y toucher : à corriger la prochaine fois que ces fichiers changent. — open
- N2 — minor — `e2e/tests/undo-deletion-last-card.spec.ts:5-7,19` — Le test choisit ses éléments sur des textes français (« Annuler la suppression », « 1 carte supprimée. », « Aucune carte »), alors que la doctrine demande des repères stables. C'est l'habitude de tout `e2e/`, et le test est gelé : rien à faire dans cette story. — open

Hors de ce diff, pour mémoire : #129 (échec d'annulation muet quand deux suppressions se suivent) reste dans le même composant, exclu par le ticket.

## Non vérifié
- **`make test-e2e`** sur la stack Docker : prévu au ship, non lancé. Mes essais ont tourné sans Docker.
- **Safari, Firefox, un vrai téléphone** : seul Chromium a servi. À faire : sur un téléphone, supprimer la seule carte d'un deck, attendre 5 s, annuler.
- **Lecteur d'écran** : à faire avec VoiceOver, supprimer la seule carte et écouter si « 1 carte supprimée. » est annoncé.
- **Clavier** : d'après la fiche, le focus revient en haut de la page après la suppression, et il faut 10 fois Tab pour atteindre le bouton, qui part après 10 s. Ce diff ne gère pas le focus ; je n'ai pas comparé avec un deck qui garde des cartes. À faire : essayer au clavier et dire si le délai suffit.
- **Deck d'une autre personne** dont on supprime la seule carte avec le droit d'édition : non essayé.
- `make test-stack`, `make security`, `make test-turso` : non lancés, ni Docker ni l'API ne changent.
- `Deploy`, `Smoke test`, `Rollback`, `Secret scan` : `—` dans `AGENTS.local.md`, non lancés.

## Verdict
Max severity: minor
Ship allowed: yes
