---
validated: yes
validated by: reviewer
---
# Acceptance tests — s50-no-email-sharing

> Written by the implementer in tests mode and committed with the tests, alone:
> `test(s50-no-email-sharing): acceptance tests`. `ztp-gate` is not installed in this project:
> the reviewer checks by hand, with `git diff`, that the files below have not changed since.
> The verdict is written by the reviewer in tests mode.

## Frozen files
- api/tests/services/test_no_email_sharing.py
- api/tests/routes/test_no_email_sharing_routes.py

They import `outcome` from a test frozen by s46 (`test_passwords.py`), and shared helpers that are
not frozen: `services/conftest.py`, `routes/conftest.py`, `new_deck` (`services/test_decks.py`),
`tag` (`services/test_folders.py`) and `whole_database.py`. AC4 has no test: it is a `UI check`
(task 8). No skeleton: every function already exists.

## Red run

`Test focused` on the two files, on the code of `9d45b46`: 4 failed, each on an assertion.

| Criterion | Fails on |
|---|---|
| AC1 | `told == …NEEDS_PSEUDONYM`: the eight shares with an address are accepted |
| AC2 | `[(one.text, one.line) …] == expected`: `ghost@example.com` is `address`, not `unknown` |
| AC3 | `{… shared …} == same_for_all(refused)`: 204 for three addresses, `share_with_self` for mine |
| AC5 | `….get("share_by_address") is True`: `None`. It is the last assertion: all the others pass |

## Proven able to fail

In a copy outside the repository, deleted since. With a trial of tasks 2 to 4 of the plan, the four
tests pass. Then one fault at a time, on this trial:

| Fault | Red |
|---|---|
| Refusal of `share` placed after `share_with_self` | AC3, on my own address |
| Refusal after `find_by_email`, before `share_with_self` | **None**: the answer does not change. See below |
| Refused only if the address has an account, or only if it has none | AC1, AC3 |
| No refusal; or refused with `person_unknown` | AC1, AC3 |
| Refused for decks only; not for a card; not for labels; not for a personal tag; not for a folder already shared | AC1, each time |
| Not refused when an invitation already waits; or when who shares has an account of Google | AC1, each time |
| Refused, but the invitation is kept; or the old one is deleted | AC1, on `read_all`, each time |
| Everything refused without Google, pseudonyms included | AC1, on the last assertion |
| `_read` forgets to pass `addresses` | AC2, AC3 |
| `_invite` filters the addresses after reading | AC2, on the preview; AC3 |
| `_read` relabels the lines after reading | AC2: the second `ghost` is `duplicate` |
| Right preview, but `_invite` reads the addresses | AC2, AC3, on what is sent |
| The same for `create_group` only | AC2, on the invitations of the group |
| The same for `invite` only | AC2, AC3 |
| The preview says something else of my own address | AC2, AC3 |
| A list that holds an address is refused whole | AC2, AC3 (AC2 by the exception itself) |
| `share_by_address` true in every mode | AC1, AC2, AC3 |
| Field absent, or always false | AC5 |

**The other half of AC5**, already true today, was tried on the code of today and on the trial:

| Fault | On | AC5 fails on |
|---|---|---|
| `share` refuses every address, whatever the mode | Both | The share: 422 instead of 204 |
| The lists know no address, whatever the mode | Both | The preview: `unknown` instead of `address` |
| `share_by_address` false with the fake Google | Trial | The share: 422 instead of 204 |
| The invitation to a deck is accepted but not kept | Today | The deck: 404 for the person who signs up |
| The invitation to a group is accepted but not kept | Today | The list of invitations: empty |

**What stays unseen.** No test sees a lookup of the person made before the refusal, as long as it does
not change the answer. The plan forbids it (« Run interdicts »): it is checked by reading `share`.

## Findings

Review of d3b7deb, 2026-12-23, in tests mode. One row per criterion AC1 to AC5: one test for each of
AC1, AC2, AC3 and AC5, the `UI check` for AC4, none beyond the plan, each in the file and the layer
that the plan gives; 4 tests now and 9 planned for a budget of 25. No skeleton. The four fail on their
assertion, at the lines given above. With a trial of tasks 2 to 4 of the plan, outside the repository,
they pass, together and each alone, on SQLite, and so do the other tests of the API (the 66 that need
`.env.example`, not copied, set aside). No critical, no major: the two files can be frozen.

**Nothing kept is missed.** `read_all` compares every column of every table: an invitation committed
before the refusal, or the old one deleted, turns AC1 red. **AC3 cannot compare wrong answers**: each is
compared with the expected one; a `limit` added for an address already taken turns it red. **The half of
AC5 already true can fail**: five faults, tried again on the trial, each turn it red before its last line.

1. **minor, open** — `api/tests/services/test_no_email_sharing.py:68` (AC1): "the app tells me to use a
   pseudonym" is held on the API side only, by the code. If the site forgets `share_needs_pseudonym` in
   `ERROR_CODES` and in the texts, it shows the unexpected error: `refusal.test.ts` stays green, because it
   compares these two lists with each other, and the script of AC4 too, because it looks for words that must
   be absent. Not worth reopening the tests: the "texts" test, still to write, can require this text in
   both languages, and the `UI check` can look for it after a refused address.
2. **note, on the lookup before the refusal** — acceptable without a test. The answer, the headers and the
   database are the same, which is what D-62 asks; a test could only count queries, so hold the way it is
   written. The code review must read `share`: the refusal comes after `can_give` and before
   `check_content`, `find_by_email`, `find_by_pseudonym` and `share_with_self`, and its condition reads only
   what was typed and the setting. `_read` already looks for each line as a pseudonym, addresses included:
   none can match, and it is the same for all. It must not gain a lookup by address.
3. **note, for the code phase** — these faults leave the four tests green. Refusal before the rights: the
   "rights" test. `share_by_address` true with `off`, or announced true by `/api/instance` without Google:
   the "modes" test, through the route. Address in capitals accepted: the "inputs" test. These three must
   be written as planned. Refusal after `check_content`: no test, even planned; it tells nothing about the
   address, so reading is enough.
