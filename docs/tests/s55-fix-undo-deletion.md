---
validated: no
validated by: —
---
# Acceptance tests — s55-fix-undo-deletion

> Written by the implementer in tests mode and committed with the tests, alone, in two commits: the
> second one extends AC1, before any review or product code. The frozen version is the last one.
> `ztp-gate` is not installed in this
> project: the reviewer checks by hand, with `git diff`, that the file below has not changed since.
> The verdict is written by the reviewer in tests mode.

## Frozen files
- e2e/tests/undo-deletion.spec.ts

It imports `createCards`, `expect` and `test` from `e2e/tests/app.ts`, shared and not frozen. No
skeleton: the button already exists.

## Red run

On the product code of `63f3b23`, without Docker: the API in `mock` mode on port 8055 with a
throwaway database, the production build of the site on port 3055, then
`E2E_BASE_URL=http://localhost:3055 pnpm --dir e2e exec playwright test tests/undo-deletion.spec.ts`.
4 failed: the two tests at both sizes (desktop and phone), for the same reason.

| Criterion | Fails on | What passed before |
|---|---|---|
| AC1 | No alert in the page after the click: `Expected substring: "la connexion a échoué"`, `element(s) not found` | One card out of three deleted, the delay given by the API read, no alert before the click |
| AC2 | Two requests sent: `Expected: 1`, `Received: 2` | One card out of three deleted, the double click made while the answer is held, the card back in the list |

**Not with `next dev`**: its confirmation dialogs close by themselves, already noted in
`docs/reviews/s48-recovery-codes.md`. The tests then stop before the deletion, which proves nothing.

## Proven able to pass, and to fail

In a copy outside the repository, deleted since. With a trial of tasks 1 and 2 of the plan, both tests
pass five times in a row at both sizes (20 of 20). Then likely mistakes, each red at both sizes:

| Mistake | Red |
|---|---|
| The timer still runs after the failure | AC1: the alert is gone after the delay |
| The refusal is read from `useAction` instead of kept in `last` | AC1: the old alert is still there after the next deletion |
| The button keeps the cards of the failed attempt | AC1: "ARN" does not come back |
| The request is created outside the function given to `useAction` | AC2: 2 requests. Tried on the first version of the tests; its assertions have not changed since |

## What to know when reading them

- **AC1** moves the clock of the page only, by the delay the API gave plus two seconds. The API keeps
  its real time, so the new attempt is still accepted.
- **AC1** ends with another failure, then the deletion of another card: the old error must be gone, and
  the button must put back that other card ("ARN"), while the first one ("ADN") stays deleted.
- **AC1** allows `ERR_FAILED` in the console: the request it cuts. AC2 allows nothing.
- **AC2** counts once the card is back: both requests of a double click have left by then.
- Alerts are read inside `main`: Next.js has its own, outside, for page changes.
- The deck has three cards, and one always stays: with none left, the page hides the whole list, its button included.

## Findings
