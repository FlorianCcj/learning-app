---
validated: no
validated by: <reviewer | human>
---
# Acceptance tests — s52-admin-own-reports

> Written by the implementer in tests mode and committed with the tests, alone:
> `test(s52-admin-own-reports): acceptance tests`. `ztp-gate` is not installed in this project:
> the reviewer checks by hand, with `git diff`, that the files below have not changed since.
> The verdict is written by the reviewer in tests mode.

## Frozen files
- api/tests/services/test_admin_own_reports.py
- api/tests/routes/test_admin_own_reports_routes.py

They import `outcome` from a test frozen by s46 (`test_passwords.py`), and shared helpers that are
not frozen: `services/conftest.py`, `routes/conftest.py` and `new_deck` (`services/test_decks.py`).
AC5 has no test: it is a `UI check` (task 4). No skeleton: every function already exists.

## Red run

`Test focused` on the two files, on the code of `6057f61`: 3 failed, 1 passed.

| Criterion | Fails on |
|---|---|
| AC1 | `moderation(context, admin) == [(report, "sam_k", …)]`: the list is empty |
| AC2 | `outcome(remove_deck, …) == ACCEPTED`: `Forbidden`, `right_too_low` |
| AC3 | `moderation(context, admin) == [(before, …), (after, …)]`: the list is empty |
| AC4 | Green: it says what must not change. See below |

## AC4, proven able to fail

In a copy outside the repository, deleted since, one line broken at a time. Each was tried on the
code of today, and on a trial of the plan's first table (the refusals removed), where the four
tests pass.

| Broken line | On the code of today | On the trial of the plan |
|---|---|---|
| `_admin` refuses nobody | Red, on the lists of the moderation: 200 instead of 403 | Red, same assertion; the report is in the answer |
| `comment` does not check who writes (`:114`) | **Green**: `_not_on_my_deck` then refuses the creators, with the same `report_not_found` | Red, on the comment: 204 instead of 404 |
| `_removal` puts the text of the report in the reason | Red, on the search: the text is in `/api/decks/{id}/removal` | Red, same assertion |

The green one is not a hole in the test: today two guards answer for a creator, and the plan removes
the second one. From then on `:114` is the only one, and AC4 holds it.

On the trial, six more faults, each turned AC4 red: the list open to the creator only, then to a former
creator only; the comment open to a former creator only; a refused comment that answers 403; the
notification of the removal that names who reported; the export that takes the reports on my decks.

On the same trial, each refusal put back alone turned the others red: `comment`, `set_state` and the
list, AC1 and AC3; `remove_deck` and `allow_republish`, AC2 and AC3. So did a deck published again
without consent (`services/catalog.py`, `publish`): AC2 and AC3.

## Findings
