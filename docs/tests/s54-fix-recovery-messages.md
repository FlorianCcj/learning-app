---
validated: no
validated by:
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
