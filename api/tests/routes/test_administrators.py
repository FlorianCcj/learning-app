"""s49: what the acceptance tests of `test_first_admin_routes.py`, which are frozen, do not
cover."""

import logging

import pytest
from tests.routes.test_first_admin_routes import (
    ADMINISTRATOR,
    CODE,
    CODE_WRONG,
    DONE,
    become,
    told,
)
from tests.routes.test_recovery_routes import OMAR, sign_up
from tests.whole_database import read_all

from learning_app_api.store.engine import Database

INVALID = (422, {"detail": "invalid_request"})


def test_the_install_code_is_readable_nowhere(
    make_client, database_url: str, caplog: pytest.LogCaptureFixture, capfd
) -> None:
    caplog.set_level(logging.DEBUG)
    # It has a level of its own, read when the database is opened.
    caplog.set_level(logging.DEBUG, logger="sqlalchemy")
    nina, omar = make_client(install_code=CODE), make_client(install_code=CODE)
    sign_up(nina)
    sign_up(omar, OMAR)

    answers = [
        # Malformed: a field too few, a code that is not a text, one far too long.
        nina.post(ADMINISTRATOR, json={"install_code": CODE}),
        nina.post(ADMINISTRATOR, json={"pseudonym": "nina_bio", "install_code": [CODE]}),
        become(nina, CODE * 10),
        # Another account in this tab, then wrong, right, sent again, and used.
        become(nina, CODE, "omar"),
        become(nina, f"{CODE}?"),
        become(nina, CODE),
        become(nina, CODE),
        become(omar, CODE, "omar"),
    ]
    assert [told(answer) for answer in answers] == [
        *[INVALID] * 3,
        (409, {"detail": "account_changed"}),
        CODE_WRONG,
        DONE,
        (409, {"detail": "already_admin"}),
        CODE_WRONG,
    ]
    answers += [nina.get(page) for page in ("/api/me", "/api/me/export", "/api/instance")]

    kept = read_all(Database(database_url))
    assert len(kept["used_install_codes"]) == 1
    printed = capfd.readouterr()
    # The requests to the database are in the logs, without what they carry.
    assert "used_install_codes" in caplog.text
    outside = [str(kept), caplog.text, printed.out, printed.err]
    outside += [f"{answer.headers} {answer.text}" for answer in answers]
    assert [words for words in outside if CODE in words] == []


def test_every_text_sent_with_the_code_has_a_greatest_size(make_client) -> None:
    """Refused by the model, before anything reads it."""
    nina = make_client(install_code=CODE)
    sign_up(nina)

    # The right code, but for the spaces.
    assert told(become(nina, CODE.ljust(201))) == INVALID
    assert told(become(nina, CODE, "nina_bio".ljust(201))) == INVALID
    # Half a character, which only a program can send.
    half = rb'{"pseudonym": "nina_bio", "install_code": "\ud800"}'
    answer = nina.post(ADMINISTRATOR, content=half, headers={"content-type": "application/json"})
    assert told(answer) == CODE_WRONG
    # Up to there, it is read.
    assert told(become(nina, CODE.ljust(200))) == DONE
