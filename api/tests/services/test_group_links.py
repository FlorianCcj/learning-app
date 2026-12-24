"""CA-39, CA-66, CA-67, CA-81 and CA-82, with the database."""

from datetime import timedelta
from uuid import UUID

import pytest
from sqlalchemy import text
from tests.services.conftest import NOW, account

from learning_app_api.services.context import (
    AccountRequired,
    Context,
    Forbidden,
    NotFound,
    Refused,
)
from learning_app_api.services.group_links import (
    Entry,
    answer_requests,
    create_link,
    delete_old_group_links,
    join,
    list_links,
    look_up,
    revoke_link,
    set_approval,
)
from learning_app_api.services.groups import create_group, read_group, show_my_name

LATER = NOW + timedelta(days=1)


def code_of(context: Context, owner: UUID, group: UUID, **limits) -> str:
    limits = {"max_uses": None, "days": 7, "needs_approval": False} | limits
    return create_link(context, owner, group, now=NOW, **limits).code


def members(context: Context, owner: UUID, group: UUID) -> list[str]:
    return sorted(m.pseudonym for m in read_group(context, owner, group, now=NOW).members)


def test_a_link_is_limited_in_uses_in_time_or_both(context: Context, alice: UUID) -> None:
    group = create_group(context, alice, "Classe", "", now=NOW)
    with pytest.raises(Refused) as refused:
        create_link(context, alice, group, max_uses=None, days=None, needs_approval=True, now=NOW)
    assert refused.value.code == "group_link_unlimited"
    for limits in ({"max_uses": 0, "days": None}, {"max_uses": None, "days": 366}):
        with pytest.raises(Refused):
            create_link(context, alice, group, needs_approval=True, now=NOW, **limits)
    link = create_link(context, alice, group, max_uses=30, days=None, needs_approval=True, now=NOW)
    assert (link.max_uses, link.expires_at, link.needs_approval) == (30, None, True)
    assert link.code[4] == "-"


def test_the_31st_person_after_the_date_or_the_revocation_is_refused(
    context: Context, alice: UUID
) -> None:
    group = create_group(context, alice, "Classe", "", now=NOW)
    link = create_link(context, alice, group, max_uses=2, days=7, needs_approval=False, now=NOW)
    first, second, third = (account(context, name) for name in ("lea", "hugo", "nina"))
    assert join(context, first, link.code, show_name=False, now=NOW).entry is Entry.MEMBER
    join(context, second, link.code.lower(), show_name=False, now=NOW)
    with pytest.raises(Refused) as refused:
        join(context, third, link.code, show_name=False, now=NOW)
    assert refused.value.code == "group_link_used_up"
    # Someone who already used it is not counted twice.
    assert join(context, first, link.code, show_name=False, now=NOW).entry is Entry.MEMBER

    expiring = code_of(context, alice, group)
    with pytest.raises(NotFound) as too_late:
        look_up(context, third, expiring, now=NOW + timedelta(days=7))
    assert too_late.value.code == "group_code_not_valid"
    (current,) = [
        link for link in list_links(context, alice, group, now=NOW).links if link.code == expiring
    ]
    revoke_link(context, alice, current.id)
    for revoked in (expiring, "ABCD-EFGH", "nonsense"):
        with pytest.raises(NotFound):
            join(context, third, revoked, show_name=False, now=NOW)


def test_with_approval_one_enters_once_let_in_and_a_declined_request_gives_its_place_back(
    context: Context, alice: UUID
) -> None:
    group = create_group(context, alice, "Classe", "", now=NOW)
    link = create_link(context, alice, group, max_uses=1, days=None, needs_approval=True, now=NOW)
    lea, hugo = account(context, "lea"), account(context, "hugo")
    assert join(context, lea, link.code, show_name=True, now=NOW).entry is Entry.WAITING
    assert members(context, alice, group) == []
    assert look_up(context, lea, link.code, now=NOW).entry is Entry.WAITING
    with pytest.raises(Refused):
        join(context, hugo, link.code, show_name=False, now=NOW)
    (request,) = list_links(context, alice, group, now=NOW).requests
    answer_requests(context, alice, [request.id], accept=False, now=NOW)
    assert members(context, alice, group) == []

    assert join(context, hugo, link.code, show_name=False, now=NOW).entry is Entry.WAITING
    (request,) = list_links(context, alice, group, now=NOW).requests
    answer_requests(context, alice, [request.id], accept=True, now=NOW)
    assert members(context, alice, group) == ["hugo"]

    set_approval(context, alice, link.id, False)
    assert members(context, alice, group) == ["hugo"]


def test_requests_are_let_in_all_at_once(context: Context, alice: UUID) -> None:
    group = create_group(context, alice, "Classe", "", now=NOW)
    code = code_of(context, alice, group, needs_approval=True)
    for name in ("lea", "hugo", "nina"):
        join(context, account(context, name), code, show_name=False, now=NOW)
    requests = list_links(context, alice, group, now=NOW).requests
    answer_requests(context, alice, [r.id for r in requests], accept=True, now=NOW)
    assert members(context, alice, group) == ["hugo", "lea", "nina"]
    assert list_links(context, alice, group, now=NOW).requests == []


def test_a_valid_code_shows_the_group_and_asks_to_choose(context: Context, alice: UUID) -> None:
    """CA-67, CA-81."""
    group = create_group(context, alice, "élève-2nde", "", now=NOW)
    code = code_of(context, alice, group)
    lea = account(context, "lea")
    preview = look_up(context, lea, code, now=NOW)
    assert (preview.group_name, preview.entry) == ("élève-2nde", None)
    with pytest.raises(Refused) as refused:
        join(context, lea, code, show_name=None, now=NOW)
    assert refused.value.code == "show_name_missing"
    with pytest.raises(AccountRequired):
        look_up(context, None, code, now=NOW)


def test_names_go_to_those_responsible_only_if_chosen_and_until_withdrawn(
    context: Context, alice: UUID
) -> None:
    """CA-39, CA-67."""
    group = create_group(context, alice, "Classe", "", now=NOW)
    code = code_of(context, alice, group, needs_approval=True)
    lea = account(context, "lea")
    with context.database.write() as session:
        session.execute(text("UPDATE users SET first_name = 'Léa' WHERE pseudonym = 'lea'"))
    join(context, lea, code, show_name=True, now=NOW)
    (request,) = list_links(context, alice, group, now=NOW).requests
    assert (request.pseudonym, request.name) == ("lea", "Léa")
    answer_requests(context, alice, [request.id], accept=True, now=NOW)
    (member,) = read_group(context, alice, group, now=NOW).members
    assert member.name == "Léa"
    show_my_name(context, lea, group, False)
    (member,) = read_group(context, alice, group, now=NOW).members
    assert member.name is None
    for seen in (
        read_group(context, alice, group, now=NOW),
        list_links(context, alice, group, now=NOW),
    ):
        assert "example.com" not in repr(seen)


def test_only_those_responsible_manage_links_and_requests(context: Context, alice: UUID) -> None:
    group = create_group(context, alice, "Classe", "", now=NOW)
    code = code_of(context, alice, group, needs_approval=False)
    lea, eve = account(context, "lea"), account(context, "eve")
    join(context, lea, code, show_name=False, now=NOW)
    waiting = code_of(context, alice, group, needs_approval=True)
    join(context, account(context, "hugo"), waiting, show_name=False, now=NOW)
    (request,) = list_links(context, alice, group, now=NOW).requests
    (link, *_) = list_links(context, alice, group, now=NOW).links
    for refused in (
        lambda: create_link(
            context, lea, group, max_uses=5, days=None, needs_approval=False, now=NOW
        ),
        lambda: list_links(context, lea, group, now=NOW),
        lambda: answer_requests(context, lea, [request.id], accept=True, now=NOW),
        lambda: revoke_link(context, lea, link.id),
    ):
        with pytest.raises(Forbidden):
            refused()
    for hidden in (
        lambda: list_links(context, eve, group, now=NOW),
        lambda: revoke_link(context, eve, link.id),
        lambda: set_approval(context, eve, link.id, True),
    ):
        with pytest.raises(NotFound):
            hidden()


def test_old_links_are_deleted(context: Context, alice: UUID) -> None:
    group = create_group(context, alice, "Classe", "", now=NOW)
    code_of(context, alice, group, days=1)
    create_link(context, alice, group, max_uses=3, days=None, needs_approval=True, now=NOW)
    assert delete_old_group_links(context, LATER) == 0
    assert delete_old_group_links(context, NOW + timedelta(days=400)) == 1
    assert len(list_links(context, alice, group, now=NOW).links) == 1
