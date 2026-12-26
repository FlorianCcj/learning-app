---
validated: yes
track: flow
---
# Plan — s55-fix-undo-deletion (flow)

Branch: `feature/s55-fix-undo-deletion`. Source : `docs/tickets/s55-fix-undo-deletion.md` (issue #126). Faits lus sur `63f3b23`.

## Target story

Le bouton « Annuler la suppression » d'une carte tait son échec et part deux fois sur un double clic. Critères AC1 et AC2 : le ticket.

## Verified facts

**Prémisse vraie, lue dans le code, pas encore vue à l'écran.** Les tests rouges la montreront.

| Fait | Où |
|---|---|
| Le bouton appelle `run("restore", onSelection.restore(last.outcome.done))` et ignore le `Refusal` rendu | `web/app/decks/[id]/card-list.tsx:212` |
| `run()` rend le refus sans toucher à `last` ; en cas de succès, il remplace `last`, vide le choix et rafraîchit | `card-list.tsx:87-96` |
| **Piège** : `run()` reçoit une promesse déjà partie. La demande doit être créée **dans** la fonction donnée à `useAction`, sinon le verrou n'empêche pas le second envoi | `card-list.tsx:87-90`, `web/lib/use-send.ts:16-24` |
| `useAction` ne lance qu'une action à la fois et garde `refusal` jusqu'à l'appel suivant : rien ne l'efface de l'extérieur | `web/lib/use-send.ts:10-28` |
| Une minuterie efface `last`, donc le message et le bouton, `undoSeconds` après la suppression ; sans `undoSeconds`, pas de minuterie | `card-list.tsx:81-85` |
| Le délai vaut 10 s (`CARD_UNDO_SECONDS`). L'API accepte 10 s de plus, puis répond `card_not_found` | `config.py:98`, `services/selection.py:141-145` |
| Une carte déjà remise donne aussi `card_not_found` : c'est le faux échec du double clic | `store/decks.py:164-176` |
| Seul un échec de la première tranche de 500 rend un `Refusal`. Une tranche suivante passe dans `kept`, déjà affiché | `web/lib/api/selection.ts:22-29` |
| Même disposition ailleurs : le bouton, puis `<Message kind="error">{errorText(refusal)}</Message>`, qui porte `role="alert"` | `web/app/decks/cancel-deletion.tsx:26-34`, `web/components/ui/message.tsx` |
| Textes existants : `network` « Rien n'est enregistré : la connexion a échoué. Réessayez. », `card_not_found` « Cette carte n'est plus accessible. » | `web/messages/fr.json:371,315` |
| `node --test` n'affiche aucun composant ici : seul le navigateur voit ce défaut | `web/**/*.test.ts` |
| Un test échoue sur toute erreur de console non annoncée : une demande coupée demande `allowedErrors` | `e2e/tests/app.ts:6-21` |

## Open questions

- Réponse perdue alors que la carte est revenue : l'écran dit « Rien n'est enregistré », et le nouvel essai répond « Cette carte n'est plus accessible », puis la liste la montre. Même limite sur les autres boutons du site. Hors de cette correction.

## Escalation check

Migration : non · nouvel écran : non · droit : non · contrat d'API : non · dépendance : non.

## Tasks (ordered)

1. [x] `card-list.tsx` : passer le bouton par `useAction`, la demande étant créée dans sa fonction (AC2).
2. [x] `card-list.tsx` : sur un refus, garder dans `last` la suppression, son refus, et retirer `undoSeconds` pour arrêter la minuterie. Afficher ce refus sous le bouton, par `errorText` (AC1). Toute action suivante remplace `last`, donc efface l'erreur.

## Run interdicts

- Aucun autre fichier de produit que `web/app/decks/[id]/card-list.tsx`. Ni l'API, ni `use-send.ts`, ni un autre bouton.
- Aucun texte nouveau dans `web/messages/` : ceux qu'il faut existent.
- Pas de bouton désactivé pendant l'envoi : il perdrait le focus (`use-send.ts:8`).
- L'erreur n'est pas dans la zone `role="status"` : elle serait annoncée deux fois.
- `.env` et `.env.*` ne sont jamais lus ni copiés, sauf `*.example`.

## The point everything turns on

Le refus est gardé dans `last`, pas lu dans `useAction` : sinon une erreur ancienne réapparaîtrait à la suppression suivante. À comparer : la minuterie (`card-list.tsx:81-85`), qui ne doit plus effacer l'erreur ; et une suppression faite après l'échec, qui doit repartir sans erreur et avec sa minuterie.

**Conséquence choisie** : après un échec, le bouton reste au-delà des 20 s que l'API accepte. Un essai trop tardif répond alors « Cette carte n'est plus accessible ». L'autre choix, retirer le bouton à 10 s, laisserait « Réessayez » sans rien à cliquer.

## Files touched

`web/app/decks/[id]/card-list.tsx`, `e2e/tests/undo-deletion.spec.ts` (nouveau), le ticket, ce plan, `docs/tests/s55-fix-undo-deletion.md`.

## Acceptance tests

| Criterion | Test (file › name) | Layer |
|---|---|---|
| AC1 | `e2e/tests/undo-deletion.spec.ts` › `AC1 …` | navigateur |
| AC2 | `e2e/tests/undo-deletion.spec.ts` › `AC2 …` | navigateur |

- **AC1** : supprimer une carte, couper `**/api/selection/restore`, cliquer. L'alerte montre le texte et le code `network`. L'horloge de la page avance de plus de 10 s (`page.clock`, pas d'attente réelle) : alerte et bouton sont encore là. Rétablir, cliquer : « 1 carte remise. », la carte est dans la liste, l'alerte a disparu. Puis un nouvel échec, suivi de la suppression d'une autre carte : l'ancienne erreur n'est plus là, et le bouton est celui de cette suppression.
- **AC2** : retenir `**/api/selection/restore`, double-cliquer, relâcher. **Une** demande comptée, « 1 carte remise. », aucun « laissée telle quelle », la carte est dans la liste.

## Test strategy

**2 sur 25**, tous deux dans le navigateur : deux défauts indépendants, qu'aucune autre couche ne voit. `selection.spec.ts` couvre déjà l'annulation qui réussit et ne change pas.

- **Rouge** : contre l'app lancée sans Docker (API en mode `mock` et site construit par `pnpm build`, ports 8055 et 3055, base jetable ; sous `next dev`, les fenêtres de confirmation se ferment seules), par `E2E_BASE_URL`. Moins de disque et plus rapide que la stack.
- **`UI check`** : l'erreur sous le bouton, en français et en anglais, clair et sombre, 320 px, clavier.
- À la fin de l'exécution : `make check`, une fois.
- Au ship : `make test-e2e` avec `undo-deletion` et `selection`, bureau et téléphone.
- **Non vérifié ici** : Safari, Firefox, un vrai téléphone, un lecteur d'écran.

## Definition of Done

- Deux critères tenus, tests gelés non modifiés, un commit `fix(cards): … [#126]` après celui des tests.
- `make check` vert, inscrit dans `docs/verif/s55-fix-undo-deletion.md`.
- Revue passée. PR vers `dev` avec `Closes #126` ; la fusion est à la personne.
