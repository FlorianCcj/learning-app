---
validated: no
validated by: <reviewer | human>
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
