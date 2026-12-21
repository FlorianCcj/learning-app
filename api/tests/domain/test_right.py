"""Who may do what on an object (TAD, section 4). More paths arrive with sharing."""

from uuid import uuid7

from learning_app_api.domain.access.right import Right, effective_right


def test_the_creator_has_every_right() -> None:
    creator = uuid7()

    assert effective_right(creator, creator_id=creator) is Right.CREATE


def test_another_person_has_none() -> None:
    assert effective_right(uuid7(), creator_id=uuid7()) is None


def test_someone_without_a_session_has_none() -> None:
    assert effective_right(None, creator_id=uuid7()) is None


def test_each_right_includes_the_ones_below() -> None:
    assert Right.READ < Right.EDIT < Right.MANAGE < Right.OWN < Right.CREATE
