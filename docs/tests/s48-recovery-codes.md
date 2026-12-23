---
validated: no
validated by: <reviewer | human>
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
