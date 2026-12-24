---
validated: yes
validated by: reviewer
---
# Acceptance tests — s54-fix-recovery-messages

> Written by the implementer in tests mode and committed with the tests, alone:
> `test(s54-fix-recovery-messages): acceptance tests`. `ztp-gate` is not installed in this project:
> the reviewer checks by hand, with `git diff`, that the file below has not changed since.
> The verdict is written by the reviewer in tests mode.

## Frozen files
- e2e/tests/recovery-messages.spec.ts

It imports `expect`, `test` and `someoneElse` from `e2e/tests/app.ts`, shared and not frozen. AC4 has
no test: it is a `UI check` (task 5). No skeleton: every screen already exists.

## Red run

`make test-e2e E2E_FLAGS='"tests/recovery-messages\.spec\.ts"'` on the code of `f2be251`: 8 failed,
the four tests at both sizes (desktop and phone), for the same reason.

| Criterion | Fails on | What passed before |
|---|---|---|
| AC1 | "Vous êtes déjà connecté" is not on `/sign-in/new` after the reload | Neither screen says it without an account, nor with an account that has no password. Eight codes shown, form still there after the reload |
| AC2 | The description of the field is only its hint, without "Un seul code à la fois : 16 lettres et chiffres" | Account created, the whole set copied by the button and pasted with the keyboard, all in one line |
| AC3 | "Collez-les maintenant" is not on the screen after the copy | Eight codes shown, the text absent before the copy, the codes copied |
| AC5 | The error says "Rien n'est enregistré : la connexion a échoué. Réessayez. (code : network)" | The API answered 201, then the answer was cut. Another browser signs in to that account |

AC2 also reports a 422 in the console: today the pasted set does reach the API. Nothing allows this
error in the test, so it must be gone with the correction.

## Proven able to pass, and to fail

In a copy outside the repository, deleted since. With a quick trial of tasks 2, 3, 4 and 6 of the
plan, the four tests pass at both sizes: the assertions placed after each red one can be reached.
Then three likely mistakes, one per test, on the desktop size:

| Mistake | Red |
|---|---|
| The message is shown to every account, with or without a password | AC1, on the account without a password |
| The check of the shape forgets lower case | AC2, on the good code at the end |
| The text after the copy stays in the area kept for screen readers | AC3: the text cannot be pointed at |

The time limit of this last check (5 s) was added after that run; AC3 was replayed with it on the
correct trial only.

## What to know when reading them

- **AC1** also covers an account without a password. The table of the plan does not list this case, its
  decision on #73 does.
- **AC2** opens a new page for each wrong code: an error left by the previous one cannot answer for it.
  The last assertion counts every request of the test: one, for the good code.
- **AC5** clears the cookies before cutting the answer. `route.fetch()` keeps the session cookie of an
  answer that the page never receives: without this, the person would already be signed in.
- The tests read a short part of each text, and only the French one. The English texts and the full
  wording are left to the `UI check`.

## Findings

Review of b7d867c, 2026-12-24, in tests mode. `ztp-gate` is not installed: its check was done by hand.
One row per criterion AC1 to AC5, one test for each of AC1, AC2, AC3 and AC5, a `UI check` for AC4, none
beyond the plan; 5 tests planned for a budget of 25. The commit holds this record and the spec only.

- **Red run replayed** on the unchanged product code, desktop size: 4 failed, each on the assertion
  of the table above.
- **Nothing forbids the plan**: with a trial of tasks 2, 3, 4 and 6 outside the repository, deleted
  since, the four tests pass six times in a row at both sizes (48 of 48), run in parallel. Each one
  makes its own accounts: neither the order nor the other tests matter.
- **Sixteen faults** put in this trial, all red, each on the test of its criterion:

| Test | Faults |
|---|---|
| AC1 | The message on one screen only; the form hidden; a link to the profile; shown to an account without a password |
| AC2 | No focus; the error at the top; the request sent all the same; an empty field let through; several whole codes accepted; 15 characters accepted |
| AC3 | The text shown before the copy; no first line; an empty line after it |
| AC5 | The old text; the code `network` no longer shown; a link that forgets the page asked for |

No critical, no major. Two notes and a minor, nothing to change in the frozen file:

1. **note** — read, not tried: no test here sees that the text of #76 leaves when a second copy fails,
   nor that `recovery_wrong` stays at the top of the form (`recovery-messages.spec.ts:119` and `:67`).
   Both are decisions of the plan, not criteria: to look at in the `UI check`.
2. **note** — AC2 types a good code in lower case with spaces only. The typographic dash and the
   non-breaking space belong to `web/lib/recovery-code.test.ts`, still to write with task 3. The final review
   must find it: it carries the point everything turns on.
3. **minor** — four browser scenarios where the doctrine asks for one per story. The plan gives the
   reason (independent defects, no other layer shows these screens) and it holds.

**The frozen version is the one of b7d867c.**
