---
validated: yes
validated by: reviewer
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

Review of 2164a68, 2026-12-26, in tests mode. `ztp-gate` is not installed: its checks were done by
hand. One row and one test per criterion, AC1 and AC2, none beyond the plan, in the file and the layer
it gives; 2 tests for a budget of 25, no override. The two commits hold this record and the spec only,
no product code and no skeleton. `tsc --noEmit` in `e2e/` passes, and Playwright lists the 4 runs
announced.

**The browser was not started by this review.** The red run and the four faults are taken from the
record. Read against the code, they hold: today the button drops the refusal (`card-list.tsx:212`), so
AC1 stops at line 48 of the spec, and nothing prevents a second request, so AC2 stops at line 101,
after the card is back. Neither can fail earlier for an import or a setup.

No critical, no major. Nothing to change in the frozen file:

1. **minor** — no test sees the delay itself. If the code removes the timer altogether
   (`card-list.tsx:85-89`), the button stays for ever after any deletion, and AC1, AC2 and
   `selection.spec.ts` stay green (read, not tried). The plan wants a deletion made after a failure to
   have its timer again; neither criterion asks for it. The final review must check it, by reading and
   on screen: a deletion with no failure, then one after a failure, both lose the button after 10 s.
2. **minor** — two browser scenarios where the doctrine asks for one per story. The plan gives the
   reason (two independent defects, no other layer shows this component) and it holds.
3. **minor** — `undo-deletion.spec.ts:48` asks for the words of the error as well as its code: a new
   wording breaks the test without a defect. Line 49, the code, was enough.
4. **note, for the code phase** — two cases of an answer that comes late, which no test sees. The
   delay ends while the request is on its way, then it fails: the error and the button must still show
   (AC1). Another deletion succeeds meanwhile, then the undo fails: the old deletion must not take the
   place of the new one in `last`, or the new one loses its button.

**The frozen version is the one of 2164a68**, not of 3bdd330. The usual search of the commit
`test(s55-fix-undo-deletion): acceptance tests` finds 3bdd330 and shows a false change: later checks of
the freeze compare with 2164a68.
