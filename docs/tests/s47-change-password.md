---
validated: yes
validated by: reviewer
---
# Acceptance tests — s47-change-password

> Written by the implementer in tests mode and committed with the tests, alone:
> `test(s47-change-password): acceptance tests`. `ztp-gate` is not installed in this project:
> the reviewer checks by hand, with `git diff`, that the files below have not changed since.
> The verdict is written by the reviewer in tests mode.

## Frozen files
- api/tests/services/test_change_password.py
- api/tests/routes/test_change_password_routes.py

Both import helpers from `test_passwords.py` and `test_password_routes.py`, frozen by s46.

## Findings

Review of 5f1d280, 2026-12-23, in tests mode. `ztp-gate` is not installed: its check was done by
hand. One row per criterion AC1 to AC6, one test function per row, none beyond the plan; 6 tests now
and 12 planned for a budget of 25. Each one fails on its assertion, and the skeletons carry no logic.
With a trial implementation of the plan, outside the repository, the six pass on SQLite and on the
Turso server. Fourteen faults put in it one at a time each turned the expected test red.

1. **minor, open, does not block** — `api/tests/routes/test_change_password_routes.py:23` (AC2)
   requires a 204 with an empty body. The plan of s47 says so, but no criterion does, and AC8 of s48
   will give the new recovery codes, probably in this same answer. s48 may then have to change this
   line: its plan must say so. Nothing to do in s47.
