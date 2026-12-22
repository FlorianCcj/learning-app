---
validated: no
validated by: reviewer
---
# Acceptance tests — s46-password-sign-in

> Written by the implementer in tests mode and committed with the tests, alone:
> `test(s46-password-sign-in): acceptance tests`. `ztp-gate` is not installed in this project:
> the reviewer checks by hand, with `git diff`, that the files below have not changed since.
> The verdict is written by the reviewer in tests mode.

## Frozen files
- api/tests/test_password_mode.py
- api/tests/routes/test_password_routes.py
- api/tests/services/test_passwords.py
- api/tests/whole_database.py

AC12 has no test: it is a `UI check` on `/sign-in/new`.

## Findings
