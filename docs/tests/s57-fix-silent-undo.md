---
validated: yes
validated by: reviewer
---
# Acceptance tests — s57-fix-silent-undo

> Written by the implementer in tests mode and committed with the tests, alone. `ztp-gate` is not
> installed in this project: the reviewer checks by hand, with `git diff`, that the file below has not
> changed since. The verdict is written by the reviewer in tests mode.

## Frozen files
- e2e/tests/undo-deletion-failed-meanwhile.spec.ts

It imports `createCards`, `expect` and `test` from `e2e/tests/app.ts`, shared and not frozen. No
skeleton: the tests call the screen only. The two new texts are not written yet: nothing asserts them,
except the name of the button, "Réessayer", which the plan sets.

## Red run

On the product code of `dc7458d`, without Docker: the API in `mock` mode on port 8057 with a throwaway
database, the production build of the site on port 3057, both on localhost only, then
`E2E_BASE_URL=http://localhost:3057 pnpm --dir e2e exec playwright test tests/undo-deletion-failed-meanwhile.spec.ts`.
`Test focused` runs pytest, which cannot run this file. 4 failed: each test at both sizes (desktop and
phone), for the same reason.

| Criterion | Fails on | What passed before |
|---|---|---|
| AC1 | The alert with `network`, `element(s) not found`, line 65 | A deck of two cards, "ADN" deleted, its undo sent and held, "ARN" deleted, "Aucune carte" and the button of "ARN" shown, the clock stopped at half the delay |
| AC2 | The alert with `card_not_found`, `element(s) not found`, line 111 | The same, without the clock |

`tsc --noEmit` in `e2e/` passes.

## Proven able to pass, and to fail

In a copy outside the repository, deleted since. With a trial of the plan's tasks, both tests pass five
times in a row at both sizes (20 of 20). Then likely mistakes, each red at both sizes:

| Mistake | Red |
|---|---|
| "Réessayer" calls the undo of the main place: the first card takes the place of the other (F1) | AC1, line 79 |
| The same, and the first error stays too: two alerts | AC1, line 78 |
| "Réessayer" starts the delay of the other card again (F1) | AC1, line 88 |
| A new attempt that fails keeps the old reason | AC1, line 78 |
| Only a failed request is kept, not a refusal by the API | AC2, line 111 |
| The failure waits until the other card has lost its button | AC1, line 65; AC2, line 111 |
| The failure takes the place of the other card | AC1, line 66; AC2, line 111 |
| The failure starts the delay of the other card again | AC1, line 88 |
| The failure stops the delay of the other card | AC1, line 88 |
| The new button is also called "Annuler la suppression" | AC1, line 66 |
| "Réessayer" is there even when the API refused | AC2, line 112 |
| "Réessayer" hides the error and sends nothing | AC1, line 78 |
| The card is back, the error stays | AC1, line 96 |
| The empty deck shows nothing once the delay is over | AC1, line 89 |
| The failure goes with the button of the other card | AC1, line 89; AC2, line 117 |
| The failure goes when the other card is put back | AC2, line 117 |

## What to know when reading it

- **Only the first restore request is held** (`times: 1`), and in AC1 the second one is refused by the
  test. The next ones reach the API: the last "Réessayer" and "Annuler la suppression" really put the
  card back, and the list comes from the server.
- **AC1, the first new attempt** gets the answer of the API to too many requests (429), not a cut
  network. With the same code as before, nothing on the screen would tell the new failure from the old
  one, and the lines after it could pass before its answer. The new code proves the answer is there.
- **AC1, the clock**: the failure arrives at half the delay, with the clock of the page stopped. It must
  show at once, and a delay started again by it would end 5 seconds too late. The API keeps its real
  time, so it still accepts the card.
- **AC1** allows `ERR_FAILED` and `status of 429` in the console: the two requests it makes fail. AC2 allows no error.
- **AC2, last line**: the plan's text for this test stops at the other card put back. The alert that
  stays then comes from its table "Ce que voit la personne".
- Alerts are read inside `main`: Next.js has its own, outside, for page changes.
- **Not seen by these tests**, left to the `UI check` of the plan: the first card fails once the undo of
  the other one is sent, or has failed; two failures at once; a double click; another action that
  succeeds or is refused; the new texts.

## Findings

Review of `0991c00`, in tests mode: refused, one major and one minor. Both corrected, to review again.

1. **F1, major, corrected** — AC1 clicked "Réessayer" only once the button of the other card had gone:
   nothing checked that a new attempt leaves that card alone. AC1 now makes a first new attempt, which
   fails, at half the delay (lines 70 to 81). The two wrong fixes of the review are red, at lines 79
   and 88.
2. **F2, minor, corrected** — the list above did not name the case where the first card fails after the
   undo of the other one was sent or has failed.

Second review, on `cc23659`: F1 and F2 closed, replayed on production builds.

- **F3 (minor, does not block)**: a new attempt that succeeds while the other card still has its button is
  not covered. A wrong fix that replaces the message and the button of the other card with "1 carte
  remise." stays green. Left to the `UI check` and to the code review.
