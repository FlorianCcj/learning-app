---
validated: no
validated by: —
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
