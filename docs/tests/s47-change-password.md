---
validated: no
validated by:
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
