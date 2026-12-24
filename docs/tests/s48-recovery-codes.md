---
validated: yes
validated by: reviewer
---
# Acceptance tests — s48-recovery-codes

> Written by the implementer in tests mode and committed with the tests, alone:
> `test(s48-recovery-codes): acceptance tests`. `ztp-gate` is not installed in this project:
> the reviewer checks by hand, with `git diff`, that the files below have not changed since.
> The verdict is written by the reviewer in tests mode.

## Frozen files
- api/tests/services/test_recovery_codes.py
- api/tests/routes/test_recovery_routes.py

Both import helpers from tests frozen by s46 (`test_passwords.py`, `test_password_routes.py`,
`whole_database.py`) and s47 (`test_change_password.py`).

## Findings

Review of cb02c4b, 2026-12-23, in tests mode. `ztp-gate` is not installed: its check was done by
hand. One row per criterion AC1 to AC10, one test function per row, none beyond the plan; 10 tests
now and 13 planned for a budget of 25. Each one fails on its assertion, and the skeletons carry no
logic. With a trial implementation of the plan, outside the repository, the ten pass on SQLite and on
the Turso server: none forbids what the plan asks. Forty-one faults were put in it one at a time:
thirty-nine turned a test red, two did not (1 and 2 below).

1. **major, closed by a421ff8** (see the second review below) — `api/tests/routes/test_recovery_routes.py:143` (AC3), the case
   "code of someone else" does not test what it says. Its code belongs to lou, whose codes are kept
   under another secret: they are unreadable here, so they are refused for that, whoever types them.
   With the rule "a code only opens its own account" removed from the trial implementation, the ten
   tests stay green. To fix: take the code of another person whose codes are readable, for example a
   fourth one who signs up with `browser()`. Tried outside the repository: the ten tests pass with the
   right code, and AC3 turns red without the rule. No test more.
2. **note, nothing to do here** — one key for all the accounts leaves the ten tests green. The plan
   gives this rule to another test, `services/test_recovery_rules.py` (a row copied to another
   account), to write with the code. The same for two uses of a code at the same moment.
3. **note, nothing to do here** — `api/tests/test_contract.py`, not frozen, is red at this commit: the
   skeletons bring new secret fields, which task 6 of the plan declares.

### Correction by the implementer, 2026-12-23

Finding 1: the case "code of someone else" now takes the code of zoe, a fourth person who signs up
under the same secret. At the end of the refusals, the same code opens her own account: it was
readable, and good. No test more, and nothing else changed.

- In a trial implementation outside the repository, the ten tests pass on SQLite and on the Turso
  server. When the code of any account opens every account that has codes, AC3 turns red, on that case
  alone; before the correction, the ten stayed green.
- Red run on the skeletons: 10 failed, each on its assertion.

### Second review, a421ff8, 2026-12-23

Judged: `git diff cb02c4b a421ff8 -- api/`, and its effect on AC3. Finding 1 is **closed**, and the ten
tests can be frozen.

- The fault of finding 1, replayed: AC3 turns red, on "code of someone else" alone, which gets a 200.
  The ten faults on the refusals and the limit replayed with it still turn AC3 red.
- The correct trial implementation passes the ten tests, on SQLite and on the Turso server.
- The last assertion, zoe with her own code, only asks what AC2 asks. It comes after the comparison of
  the refusals and shows that her code was good; the limit is counted on other addresses.
- Red run in the worktree: 10 failed, each on its assertion.

**The frozen version is the one of a421ff8**, not of cb02c4b: later checks of the freeze compare with
a421ff8.
