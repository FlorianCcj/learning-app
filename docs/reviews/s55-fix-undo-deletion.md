# Review — Story s55-fix-undo-deletion

> Revue en contexte neuf. Chaque constat est classé : critical / major / minor.
> Diff relu : `git diff d50cf53c64b05a8f54bd7d92f263e1c73534434e 4645b6b` (la correction de M1, M2 et M3, et le code qu'elle touche)

Review status: complete
Reviewed head: 4645b6bd04562827e4682b018393f4cd242ba284
Review scope: correction

## Fix history

| Attempt | Trigger | Before | After | Status | Duration / evidence |
| --- | --- | --- | --- | --- | --- |
| 1 | major (M1, M2 et M3, demandé par la personne) | d50cf53c64b05a8f54bd7d92f263e1c73534434e | 4645b6bd04562827e4682b018393f4cd242ba284 | reviewed | Début 2026-12-26T11:14Z. M1, M2, M3 et M4 fermés ; M5 reste ; M6 (major) et M7 (minor) ouverts |

Critical fixes used: 0 / 2
Major fixes used: 1 / 1
Fix action: none (rien de bloquant ; plus d'essai pour un major, M6 est à la décision de la personne)

## Conformité au plan
- [x] Tâches 3 et 4 présentes, rien de plus. Six fichiers de produit, tous permis par l'interdit modifié.
- [x] Interdits respectés : ni API, ni `use-send.ts`, ni texte nouveau, bouton non désactivé, erreur hors de `role="status"`.
- [ ] Tâche 4, « Une action refusée ne retire rien » : pas toujours vrai, voir M7.

## Ce que fait la correction
- [x] **Verrou** : une entrée par suppression, retirée une fois la réponse traitée, réussie ou non. La liste `done` sert de clé et reste le même objet d'un essai à l'autre : le double clic est bien arrêté, et le nouvel essai est possible.
- [x] **Délai de l'autre suppression** : gardé, la réponse de la première ne le relance pas.
- [x] **Composants partagés** : `onSaved` est facultatif et appelé seulement après une réussite. Autres usages ouverts, sans changement : `decks/[id]/page.tsx` (étiquettes et dossier d'un deck), `review-session.tsx` (copier, signaler), `card-errors/[id]/close-error.tsx` (son `onSaved` existait déjà).
- [x] Aucune référence inventée, aucune décision contredite. `docs/review-rules.md` absent.

**Taille** : justifiée pour `card-list.tsx`, une vingtaine de lignes. Pour M2, cinq fichiers pour un effet limité, c'est beaucoup, mais c'est un rappel facultatif déjà employé par `EditCard`. Plus court, presque pareil : ne pas toucher `copy-card.tsx` (utile seulement si on copie dans le même deck) ni `report-error.tsx`. Je ne demande pas de le défaire.

## Tests
`ztp-gate` n'est pas installé : contrôles faits à la main.

- [x] Fiche à jour, prise comme preuve : l'arbre `10d4548` est identique à HEAD hors de `docs/`, codes de sortie à 0. Repris sans relancer : `make check` (API 1012, site 71). `docs/verif/` ne contient que sa fiche.
- [x] Gel tenu : `undo-deletion.spec.ts` est identique à `2164a68`.
- [x] 4 tests sur 25.
- [x] Neutralisation, dans une copie hors du dépôt, sur un build de production, en bureau et en téléphone :

| Build | Résultat |
|---|---|
| Code de la correction, deux specs | 8 réussis sur 8 |
| Un seul verrou pour toutes les suppressions | M1, M3 : 2 rouges, ligne 52 |
| La réponse prend toujours la place | M1, M3 : 2 rouges, ligne 60 |
| Minuterie sans effet | M1, M3 : 2 rouges, ligne 80 |
| Étiquettes sans effacement | M2 : 2 rouges, ligne 115 |

  Le nouveau spec exerce donc bien M1, M2 et M3. Worktree jamais modifié, copie supprimée, serveurs arrêtés.

## Écrans
Ouverts par moi, Chromium, 1280 px, français. A (« ADN ») est annulée, B (« ARN ») est supprimée avant la réponse :

| Ordre | Vu |
|---|---|
| B remise, puis A réussit | Les deux cartes sont là |
| A réussit, B a son bouton | A est là, B garde son bouton |
| A échoue, B a son bouton, son délai passe | **Rien ne dit que A a échoué** : M6 |
| A échoue, B échoue, nouvel essai réussi | « 1 carte remise. » : B revient, **A reste supprimée sans un mot** : M6 |
| Suspension pendant l'attente, puis A échoue | L'erreur et le bouton de A s'affichent |
| Nouvel essai en cours, étiquettes posées, puis échec | L'erreur part, puis revient avec son bouton : c'est un nouvel échec, normal |
| Même cas, puis réussite | « 1 carte remise. » |

Repris de la fiche : les autres actions du menu d'une carte, et `/shared-cards`.

## Constats
- M1 — major — `web/app/decks/[id]/card-list.tsx` — Seconde annulation ignorée pendant la première. — **closed** : vue à l'écran, les deux cartes reviennent ; test rouge si le verrou redevient commun.
- M2 — major — `web/app/decks/[id]/card-list.tsx`, `card-actions.tsx` — Erreur qui restait après des étiquettes ou le menu d'une carte. — **closed** : test M2 vert, rouge sans l'effacement ; les actions du menu sont dans la fiche.
- M3 — minor — `web/app/decks/[id]/card-list.tsx` — Une annulation réussie retirait le bouton d'une autre suppression. — **closed** : vu à l'écran, test rouge sans la règle.
- M4 — minor — Minuterie normale vue par aucun test. — **closed** : `undo-deletion-meanwhile.spec.ts:80` devient rouge sans elle.
- M5 — minor — `e2e/tests/undo-deletion.spec.ts:48`, `e2e/tests/undo-deletion-meanwhile.spec.ts` — Quatre scénarios de navigateur là où la doctrine en demande un, choisis sur des textes français. La raison du plan tient : aucune autre couche ne voit ce composant. — open
- M6 — **major** — `web/app/decks/[id]/card-list.tsx:121-123` — **L'échec de A ne s'affiche jamais si B a encore son bouton.** AC1 demande que l'erreur s'affiche ; ici la carte reste supprimée sans que la personne le sache, ce que l'issue corrige.
  - Pas une régression : `d50cf53` le faisait déjà et la fiche le montrait. **Ma première revue aurait dû le relever.**
  - Le plan l'écrit comme un choix, mais le ticket ne fait pas d'exception à AC1, et rien ne montre que la personne l'a accepté.
  - Pas critical : il faut une première demande lente qui échoue, et une suppression acceptée entre-temps.
  - La raison du plan (« deux boutons du même nom, ou un texte nouveau ») ne tient pas : on peut garder l'échec de A de côté et le montrer quand B est remise ou que son délai est passé. L'écran le fait déjà quand A échoue après B.
  - À décider : corriger, ou accepter et l'écrire dans AC1. — open
- M7 — minor — `web/app/decks/[id]/card-list.tsx:95-105` — Lu, non essayé : si l'API refuse toutes les cartes d'une suppression, d'une suspension ou d'un déplacement groupés, `run()` remplace quand même `last`. L'annulation échouée et son bouton partent, alors que le plan et le message du commit disent qu'une action refusée ne retire rien. La raison du refus s'affiche. Existait avant. — open

## Première revue (`d50cf53`), pour mémoire
Constats M1 à M5, repris ci-dessus. Le rapport complet est dans le commit `a86724f`. Toujours valables, car ce code n'a pas changé : textes des erreurs (`network`, `too_many_requests`, `http_502`), place et aspect du bouton et de l'erreur, clavier.

## Non vérifié
- **`make test-e2e`** sur la stack Docker : prévu au ship, non lancé.
- **Safari, Firefox, un vrai téléphone** : seul Chromium a servi. À faire : sur un téléphone, supprimer une carte, passer en mode avion, annuler, lire l'erreur, rétablir le réseau, réessayer dans les 20 s.
- **Lecteur d'écran** : à faire avec VoiceOver, écouter l'erreur après un premier échec, puis après un second. Le texte ne change pas la deuxième fois : il n'est peut-être pas relu.
- **Vraie limite de demandes (429)** et plus de 500 cartes d'un coup : non essayés contre l'API.
- **Réponse perdue alors que la carte est revenue** : limite connue, notée dans le plan.
- **Actions du menu d'une carte** (sauf « Suspendre », dans le test) et `/shared-cards` : repris de la fiche, non rejoués.
- **M7** : lu seulement. À faire : dans le deck d'une autre personne, avec le droit d'édition, supprimer sa propre carte, faire échouer l'annulation, puis supprimer une carte de l'autre.
- `make test-stack`, `make security`, `make test-turso` : non lancés, ni Docker ni l'API ne changent.
- `Deploy`, `Smoke test`, `Rollback`, `Secret scan` : `—` dans `AGENTS.local.md`, non lancés.

## Verdict
Max severity: major
Ship allowed: yes
