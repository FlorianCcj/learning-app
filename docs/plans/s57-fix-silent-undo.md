---
validated: yes
track: flow
---
# Plan — s57-fix-silent-undo (flow)

Branch: `feature/s57-fix-silent-undo`. Source : `docs/tickets/s57-fix-silent-undo.md` (issue #129). Faits lus sur `dc7458d`.

## Target story

L'échec de l'annulation de A ne s'affiche jamais si une autre suppression, B, a encore son bouton. Critères AC1 et AC2 : le ticket.

## Verified facts

**Prémisse vraie** : lue dans le code, et vue à l'écran pendant #126. Les tests rouges la montreront de nouveau.

| Fait | Où |
|---|---|
| L'écran n'a qu'une place, `last`. La réponse de A est jetée si une autre suppression y est encore annulable, échec compris | `web/app/decks/[id]/card-list.tsx:79`, `:121-123` |
| **Deux sortes d'échec.** Toute la demande échoue : un `Refusal`. L'API répond mais refuse des cartes : un `Outcome` avec `kept`. Les deux sont jetés | `card-list.tsx:116-119`, `web/lib/api/selection.ts:22-39` |
| **Le délai compte** : l'API n'accepte de remettre une carte que 20 s après sa suppression (10 s, plus 10 s de marge), puis répond `card_not_found` | `api/src/learning_app_api/services/selection.py:141-145` |
| `undo()` commence par `setLast(kept)` : appelé tel quel pour A pendant que B est affichée, il prendrait la place de B | `card-list.tsx:113-114` |
| Le verrou `undoing` est par suppression, sa clé est la liste `done` elle-même | `card-list.tsx:81`, `:110-111`, `:126` |
| **Piège** : la minuterie repart à chaque changement de `last`. Rien de ce qui concerne A ne doit changer cet objet, sinon B gagne du temps | `card-list.tsx:90-94` |
| **Piège de s56** : sans carte et sans `last`, la liste ne rend rien. L'échec de A doit compter aussi | `card-list.tsx:141-142` |
| Une erreur vue part à l'action réussie suivante : `run()` remplace `last`, `dropFailedUndo` l'efface | `card-list.tsx:96-105`, `:131`, `:208`, `:269` |
| Un test gelé de s55 veut un seul bouton « Annuler la suppression » et aucune alerte après une autre suppression | `e2e/tests/undo-deletion.spec.ts:62-73` |
| « Réessayer » existe, mais sous `Failure` ; aucun texte ne dit qu'une carte n'a pas pu être remise | `web/messages/fr.json:421`, `:625-627` |
| Un test vérifie que les deux langues ont les mêmes clés | `web/messages/messages.test.ts` |
| Réponse de l'API : `{ done: [id], refused: [{ id, code, limit }] }` | `api/src/learning_app_api/routes/selection.py:49-59` |

## Open questions

Aucune.

## Escalation check

Migration : non · nouvel écran : non · droit : non · contrat d'API : non · dépendance : non.

## Tasks (ordered)

1. [x] `fr.json` et `en.json`, sous `CardList` : deux textes nouveaux.
   - `notRestored` : « 1 carte supprimée n'a pas pu être remise. {reason} » / « 2 cartes supprimées n'ont pas pu être remises. {reason} » ; en anglais « 1 deleted card could not be restored. {reason} ».
   - `retry` : « Réessayer » / « Try again ».
2. [x] `card-list.tsx` : garder à part les annulations échouées qui n'ont pas pu prendre la place principale, et les afficher sous le bouton de B, chacune en `Message kind="error"` (AC1, AC2).
3. [x] `card-list.tsx` : « Réessayer » renvoie la demande de A sans toucher à B (AC1). Pas de bouton quand l'API a refusé la carte : réessayer ne changerait rien, comme aujourd'hui (AC2).

**Ce que voit la personne** (A annulée, puis B supprimée avant la réponse de A) :

| Moment | À l'écran |
|---|---|
| A échoue, B a son bouton (son annulation partie, échouée ou non) | B inchangée ; dessous, l'échec de A et « Réessayer » |
| Nouvel essai de A, réussi | L'échec de A part, A est dans la liste, B inchangée |
| Nouvel essai de A, raté | L'échec reste, avec sa nouvelle raison |
| B est remise, ou son délai passe | L'échec de A reste |
| Une autre action réussit (suppression, suspension, étiquettes, menu d'une carte…) | L'échec de A part, comme une erreur part aujourd'hui |
| La même action, refusée pour toutes les cartes | L'échec de A reste |
| A échoue alors que B n'a plus de bouton | Comme aujourd'hui : A reprend la place principale |

## Run interdicts

- Produit : seulement `card-list.tsx`, `web/messages/fr.json` et `en.json`. Ni l'API, ni `web/lib/`.
- Les tests de s55 et s56 ne sont pas modifiés et restent verts.
- B garde son délai exact : l'échec ou le nouvel essai de A ne relance pas la minuterie.
- « Réessayer » n'est pas désactivé pendant l'envoi (il perdrait le focus) ; un double clic n'envoie qu'une demande.
- L'erreur n'est pas dans la zone `role="status"` : elle serait annoncée deux fois.
- M7 n'est pas corrigé ici.
- `.env` et `.env.*` ne sont jamais lus ni copiés, sauf `*.example`.

## The point everything turns on

**Montrer A tout de suite, et non quand B a fini.** L'issue proposait d'attendre. Mais l'API n'accepte de remettre A que pendant 20 s : après les 10 s de B, « Réessayer » arriverait souvent trop tard. Tout de suite, la carte peut encore être sauvée. Un bouton au nom différent évite deux boutons « Annuler la suppression ».

À comparer :
- « B est-elle encore annulable ? » se décide à l'arrivée de la réponse, sur l'état du moment, pas au clic ;
- l'objet `last` de B, le même avant et après l'échec de A ;
- le deck vide (A et B étaient les seules cartes), une fois le délai de B passé : l'échec de A est encore là.

## Files touched

`web/app/decks/[id]/card-list.tsx`, `web/messages/fr.json`, `web/messages/en.json`, `e2e/tests/undo-deletion-failed-meanwhile.spec.ts` (nouveau), le ticket, ce plan, `docs/tests/s57-fix-silent-undo.md`.

## Acceptance tests

| Criterion | Test (file › name) | Layer |
|---|---|---|
| AC1 | `e2e/tests/undo-deletion-failed-meanwhile.spec.ts` › `AC1 …` | navigateur |
| AC2 | `e2e/tests/undo-deletion-failed-meanwhile.spec.ts` › `AC2 …` | navigateur |

- **AC1** : un deck de deux cartes, A et B. Supprimer A, retenir `**/api/selection/restore`, annuler, supprimer B, puis couper la demande de A. L'alerte porte le code `network`, et « Annuler la suppression » est là. « Réessayer » une première fois, refusé par l'API (429) : l'alerte reste, avec sa nouvelle raison, B garde son bouton et son délai (ajouté après la relecture des tests, F1). L'horloge de la page (`page.clock`) avance jusqu'après le délai de B, compté depuis la suppression de B : son bouton part à l'heure, l'alerte reste, deck vide compris. Rétablir, « Réessayer » : A est dans la liste, l'alerte est partie.
- **AC2** : même départ ; la demande de A reçoit une réponse de la forme exacte de l'API, `{ done: [], refused: [{ id: <A>, code: "card_not_found", limit: null }] }`. L'alerte porte ce code, sans « Réessayer ». « Annuler la suppression » remet B.

## Test strategy

**2 sur 25**, dans le navigateur : aucune autre couche ne voit ce composant.

- **Rouge** : contre l'app lancée sans Docker (API en mode `mock`, site construit par `pnpm build`, ports 8057 et 3057, `localhost` seulement, base jetable), par `E2E_BASE_URL`. Pas `next dev`.
- **`UI check`**, en 1280 et 320 px, clair et sombre, français et anglais : chaque ligne du tableau « Ce que voit la personne » ; deux échecs à la fois ; double clic sur « Réessayer » ; clavier.
- À la fin de l'exécution : `make check`, une fois.
- Au ship : `make test-e2e` avec les quatre specs `undo-deletion*`, `selection`, `cards`, `labels` et `shared-cards`, bureau et téléphone.
- **Non vérifié ici** : Safari, Firefox, un vrai téléphone, un lecteur d'écran.

## Definition of Done

- AC1 et AC2 tenus, tests gelés non modifiés, un commit `fix(cards): … [#129]` après celui des tests.
- `make check` vert, inscrit dans `docs/verif/s57-fix-silent-undo.md`.
- Revue passée. PR vers `dev` avec `Closes #129` ; la fusion est à la personne.
