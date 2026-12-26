---
validated: yes
validated by: reviewer
---
# Acceptance tests — s56-fix-undo-last-card

> Written by the implementer in tests mode and committed with the test, alone. `ztp-gate` is not
> installed in this project: the reviewer checks by hand, with `git diff`, that the file below has not
> changed since. The verdict is written by the reviewer in tests mode.

## Frozen files
- e2e/tests/undo-deletion-last-card.spec.ts

It imports `createCards`, `expect` and `test` from `e2e/tests/app.ts`, shared and not frozen. No
skeleton: the message and the button already exist.

## Red run

On the product code of `26ca39f`, without Docker: the API in `mock` mode on port 8056 with a throwaway
database, the production build of the site on port 3056, both on localhost only, then
`E2E_BASE_URL=http://localhost:3056 pnpm --dir e2e exec playwright test tests/undo-deletion-last-card.spec.ts`.
`Test focused` runs pytest, which cannot run this file. 2 failed: the test at both sizes (desktop and
phone), for the same reason.

| Criterion | Fails on | What passed before |
|---|---|---|
| AC1 | `getByText('1 carte supprimée.')`, `Expected: visible`, `element(s) not found`, line 21 | The deck and its only card created, the card deleted from its menu, the delay given by the API read, "Aucune carte" shown: the page was computed again without the card |

## Proven able to pass, and to fail

In a copy outside the repository, deleted since. With a trial of tasks 1 and 2 of the plan, the test
passes five times in a row at both sizes (10 of 10). Then likely mistakes, each red at both sizes:

| Mistake | Red |
|---|---|
| The list is always rendered, but React creates it again when the deck becomes empty (`key`) | Line 21: no message |
| The message stays, not the button | Line 22: no button |
| The timer never ends | Line 47: the button is still there after the delay |
| The timer ends at 70 % of the delay | Line 43: no message one second before the end |
| The message goes after the delay, the button stays | Line 47: the button is still there |

## What to know when reading it

- **"Aucune carte" comes first**, as an exact text: "Aucune carte trouvée." does not count. Without this
  wait, the test could pass in the short time when the button is still there, even with the defect.
- **The delay** is the one the API gives. The clock of the page stops one second before its end, then
  goes past it: no real wait, and the speed of the machine does not change the result.
- **The second deletion** is the one that waits for the delay; the first one is undone.
- The console allows no error.
- **Not seen by this test**, left to the `UI check` of the plan: an empty deck opened directly, what else
  shows in an empty deck, all the cards deleted at once, the only card moved, a failed undo.

## Findings

None. Reviewed on `7c23a87`; red run replayed, and three wrong fixes tried, in a copy outside the repository.
