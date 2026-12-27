---
validated: yes
track: flow
---
# Plan — s56-fix-undo-last-card (flow)

Branch: `feature/s56-fix-undo-last-card`. Source : `docs/tickets/s56-fix-undo-last-card.md` (issue #128). Faits lus sur `26ca39f`.

## Target story

Supprimer la seule carte d'un deck retire aussitôt le bouton « Annuler la suppression » : la carte est perdue. Critère AC1 : le ticket.

## Verified facts

**Prémisse vraie** : lue dans le code, et vue à l'écran pendant #126. Le test rouge la montrera de nouveau.

| Fait | Où |
|---|---|
| La page n'affiche `CardList` que s'il reste des cartes | `web/app/decks/[id]/page.tsx:213` |
| Le message et le bouton viennent de `last`, un état de `CardList` : démonté, il est perdu | `web/app/decks/[id]/card-list.tsx:79`, `:226-247` |
| La suppression pose `last`, puis `router.refresh()` recalcule la page sans carte : le bouton est donc visible un court instant avant de disparaître | `card-list.tsx:96-105` |
| Les deux chemins de suppression passent par `run("delete", …)` : le menu d'une carte et la sélection | `card-list.tsx:218`, `:261` |
| Une minuterie efface `last` après `undoSeconds` (10 s, `CARD_UNDO_SECONDS`) ; après un échec de l'annulation, `last` reste jusqu'à l'action suivante | `card-list.tsx:90-94`, `:112-114`, `api/src/learning_app_api/config.py:98` |
| Sans carte, `CardList` montrerait la recherche, le filtre, « Aucune carte trouvée. », « Choisir des cartes », et une liste vide | `card-list.tsx:141-169`, `:248` |
| Le même composant sert `/shared-cards`, caché lui aussi sans carte. Personne ne peut supprimer une carte là-bas (vérifié pendant #126) : pas touché par ce défaut | `web/app/shared-cards/page.tsx:26-47` |
| Déplacer la seule carte d'un deck perd de la même façon le message « 1 carte déplacée. » | `card-list.tsx:194`, `page.tsx:213` |
| La page affiche « Aucune carte » en haut quand le deck est vide : c'est la preuve, pour un test, que la page a été recalculée | `page.tsx:87`, `web/messages/fr.json:22` |
| `node --test` n'affiche aucun composant ici : seul le navigateur voit ce défaut | `web/**/*.test.ts` |

## Open questions

Aucune.

## Escalation check

Migration : non · nouvel écran : non · droit : non · contrat d'API : non · dépendance : non.

## Tasks (ordered)

1. [x] `page.tsx` : toujours rendre `CardList`, pour que son état survive à la dernière carte (AC1).
2. [x] `card-list.tsx` : sans carte, ne montrer que le message, le bouton et son erreur. Ni recherche, ni filtre, ni choix, ni liste. Sans carte et sans action récente, ne rien rendre : un deck vide garde l'aspect qu'il a aujourd'hui (AC1, `UI check`).

**Conséquence voulue** : après avoir déplacé la seule carte d'un deck, « 1 carte déplacée. » reste affiché, comme pour une carte parmi d'autres. Même cause, même correction.

## Run interdicts

- Aucun fichier de produit hors de `page.tsx` et `card-list.tsx` (`web/app/decks/[id]/`). Ni l'API, ni `/shared-cards`.
- Aucun texte nouveau dans `web/messages/`.
- La logique d'annulation ne change pas : `run`, `undo`, `dropFailedUndo`, la minuterie. #129 n'est pas traitée ici.
- Les tests de s55 ne sont pas modifiés, même leurs commentaires sur le deck vide.
- `.env` et `.env.*` ne sont jamais lus ni copiés, sauf `*.example`.

## The point everything turns on

`CardList` doit garder la **même place** dans la page avant et après la suppression, sinon React le recrée et `last` est perdu. À comparer :

- le rendu de `page.tsx` avec une carte, puis zéro : même élément, sans `key` ni condition autour ;
- dans `card-list.tsx`, la zone `role="status"` : la même avant et après, sinon un lecteur d'écran n'annonce rien ;
- un deck vide ouvert directement : aucun bloc vide ajouté.

**Autre choix, écarté** : sortir le message et le bouton dans un composant à part, au-dessus de la liste. Il faudrait y remonter l'état et toute la logique de #126, pour le même résultat.

## Files touched

`web/app/decks/[id]/page.tsx`, `web/app/decks/[id]/card-list.tsx`, `e2e/tests/undo-deletion-last-card.spec.ts` (nouveau), le ticket, ce plan, `docs/tests/s56-fix-undo-last-card.md`.

## Acceptance tests

| Criterion | Test (file › name) | Layer |
|---|---|---|
| AC1 | `e2e/tests/undo-deletion-last-card.spec.ts` › `AC1 …` | navigateur |

**AC1** : un deck d'une carte. La supprimer par son menu. **Attendre « Aucune carte »**, sinon le test passe pendant l'instant où le bouton est encore là. Le message et le bouton sont visibles ; cliquer : « 1 carte remise. », la carte est dans la liste. La supprimer de nouveau, avancer l'horloge de la page (`page.clock`, pas d'attente réelle) un peu avant le délai rendu par l'API : le bouton est là. Puis après : le bouton et le message ont disparu.

## Test strategy

**1 sur 25**, dans le navigateur : aucune autre couche ne voit ce défaut. L'erreur, le double clic et les suppressions qui se suivent sont déjà couverts par les tests de s55.

- **Rouge** : contre l'app lancée sans Docker (API en mode `mock` et site construit par `pnpm build`, ports 8056 et 3056, sur `localhost` seulement, base jetable), par `E2E_BASE_URL`. Pas `next dev` : ses fenêtres de confirmation se ferment seules.
- **`UI check`**, en 1280 et 320 px, clair et sombre, français et anglais : le deck vide juste après la suppression ; un deck vide ouvert directement, comparé à `dev` ; toutes les cartes supprimées en une fois par « Tout choisir », puis remises ; la seule carte déplacée ; l'annulation qui échoue sur un deck vide, puis réussit ; le clavier.
- À la fin de l'exécution : `make check`, une fois.
- Au ship : `make test-e2e` avec `undo-deletion-last-card`, `undo-deletion`, `undo-deletion-meanwhile`, `selection`, `cards` et `shared-cards`, bureau et téléphone.
- **Non vérifié ici** : Safari, Firefox, un vrai téléphone, un lecteur d'écran.

## Definition of Done

- AC1 tenu, test gelé non modifié, un commit `fix(cards): … [#128]` après celui du test.
- `make check` vert, inscrit dans `docs/verif/s56-fix-undo-last-card.md`.
- Revue passée. PR vers `dev` avec `Closes #128` ; la fusion est à la personne.
