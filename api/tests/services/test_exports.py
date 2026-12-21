"""CA-52, CA-53: exporting needs an account (D-148); my data holds nobody else's."""

import json
from uuid import UUID

import pytest
from tests.services.conftest import NOW
from tests.services.test_decks import new_deck

from learning_app_api.services.context import AccountRequired, Context
from learning_app_api.services.decks import add_card
from learning_app_api.services.exports import export_deck_to_anki, export_my_data


def test_exporting_needs_an_account(context: Context, alice: UUID, lea: UUID) -> None:
    mine = new_deck(context, lea, "Brouillon")
    with pytest.raises(AccountRequired):
        export_deck_to_anki(context, lea, mine, now=NOW)
    with pytest.raises(AccountRequired):
        export_my_data(context, lea, now=NOW)
    deck = new_deck(context, alice, "Analyse")
    add_card(context, alice, deck, front="f", back="b", now=NOW)
    found = export_deck_to_anki(context, alice, deck, now=NOW)
    assert found.name == "Analyse"
    assert found.content.startswith(b"PK")


def test_my_data_has_my_decks(context: Context, alice: UUID, sam: UUID) -> None:
    deck = new_deck(context, alice, "Analyse")
    add_card(context, alice, deck, front="dérivée", back="pente", now=NOW)
    new_deck(context, sam, "Chimie")
    data = json.loads("".join(export_my_data(context, alice, now=NOW)))
    assert [found["name"] for found in data["decks"]] == ["Analyse"]
