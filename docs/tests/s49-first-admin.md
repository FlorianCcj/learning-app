---
validated: yes
validated by: reviewer
---
# Acceptance tests — s49-first-admin

> Written by the implementer in tests mode and committed with the tests, alone:
> `test(s49-first-admin): acceptance tests`. `ztp-gate` is not installed in this project:
> the reviewer checks by hand, with `git diff`, that the files below have not changed since.
> The verdict is written by the reviewer in tests mode.

## Frozen files
- api/tests/test_install_code.py
- api/tests/services/test_first_admin.py
- api/tests/routes/test_first_admin_routes.py

They import helpers from tests frozen by s46 (`test_password_mode.py`, `test_passwords.py`,
`test_password_routes.py`, `whole_database.py`), s47 (`test_change_password.py`) and s48
(`test_recovery_routes.py`).

## Findings

Review of 91e4fa1, 2026-12-23, in tests mode. One row per criterion AC1 to AC10, one test function per
row, none beyond the plan, each in the file and the layer that the plan gives; 10 tests now and 18
planned for a budget of 25. Each one fails on its assertion, and the skeletons carry no logic. With a
trial implementation of the plan, outside the repository, the ten pass on SQLite and on the Turso
server: none forbids what the plan asks. Sixty-two faults were put in it one at a time: fifty-six
turned a test red, six did not (1, 2 and 3 below). No critical, no major: the ten tests can be frozen.

1. **minor, open** — `api/tests/services/test_first_admin.py:70` (AC2): the "restart" changes
   `context.secret` alone. `settings.session_secret` stays empty before and after, and the process is
   the same. A fingerprint keyed with `context.key_for` turns AC2 red; one keyed with
   `context.settings.session_secret` leaves the ten green. Used codes kept in the memory of the process
   leave AC2 green when it runs alone; the ten together turn red, only because they share their codes.
   Today only `Context.open` and the checks of `config.py` read this setting. Not worth reopening the
   tests: the review of the code checks that the fingerprint is a plain SHA-256, read from
   `used_install_codes` (D-166). If this file is reopened for another reason, build the second context
   with `Context.open` and another `session_secret`.
2. **note, for the code phase** — no test, here or planned, reads `last_admin` in the answer of
   `GET /api/me/deletion`: AC10 stops at the service, and stays green when `DeletionPreviewAnswer` does
   not have the field. What covers it: the generated contract, the type check of the site, and the
   `UI check` of task 9.
3. **note, nothing to do here** — four faults leave the ten green, and the plan gives each rule to
   another test, to write with the code: `account_changed`, `already_admin`, the row of an erased
   account that counts as another administrator, the code kept in clear. The same, not tried, for two
   people with the same code at the same moment.
4. **note, nothing to do here** — `api/tests/test_config.py`, not frozen, is red at this commit for
   `INSTALL_CODE`: the setting is not yet in `.env.example` and `docker-compose.yml` (task 2).
5. **note, on the method** — `ztp-gate` is not installed here. Its script, run from the method's own
   repository, stops with "no acceptance criterion found": it expects `## Story`, and
   `docs/stories.md` has `### Story`. On a copy where only the heading levels change, it exits 0.
