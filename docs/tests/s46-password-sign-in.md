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

Review of 3cf1bc5, 2026-12-22, in tests mode. `ztp-gate` is not installed: its check was done by
hand. One row per criterion AC1 to AC12, one test function per row (11), AC12 as a `UI check`,
11 tests now and 19 planned for a budget of 25.

1. **major, to fix before freezing** — `api/tests/routes/test_password_routes.py:33-35` (AC1)
   cannot pass in `make test-turso`, which the plan requires and the CI runs. It puts the shared
   `database_url` in production settings; there it is `http://database:8080`
   (`tests/turso/docker-compose.yml:18`), and production refuses an address in `http://`
   (`config.py`, "DATABASE_URL must be encrypted in production"). Seen on the Turso server with a
   trial implementation of the plan: AC1 fails at line 35, the ten others pass.
   Fix: give this test its own migrated SQLite file under `tmp_path`, whatever
   `TEST_DATABASE_URL` says. Tried: it passes. The rule in `config.py` must not be loosened.
   Changed: AC1 migrates and uses its own `tmp_path / "production.db"`, no longer `database_url`.
2. **minor, does not block** — `api/tests/services/test_passwords.py:206` (AC10) stays green when
   `delete_answered` (`services/groups.py:233`) or `_in_or_invited` (`services/notifications.py:217`)
   still use an unverified address. Neither gives an access, an invitation or a notification, so AC10
   is covered. But the first would delete the invitation of the real holder of the address, and no
   planned test sees it: check both by hand when task 7 is reviewed.

AC11 going through a test client is accepted: "can only cancel" is enforced in `auth/access.py`,
and its clock is fixed.
