"""What a person can reach, and with which right. Every use case starts here: an object that
cannot be read is answered as if it did not exist (TAD, section 4)."""

from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.access.right import (
    Origin,
    Path,
    Right,
    best,
    through_deck,
    through_folder,
)
from learning_app_api.services import clock
from learning_app_api.services.context import AccountRequired, Forbidden, NotFound
from learning_app_api.store import access as store
from learning_app_api.store import accounts as account_store
from learning_app_api.store import catalog as catalog_store
from learning_app_api.store import decks as deck_store
from learning_app_api.store import links as link_store
from learning_app_api.store import review as review_store
from learning_app_api.store.access import Target
from learning_app_api.store.labels import OBJECTS
from learning_app_api.store.tables import Card, Deck, Grant, Invitation, Label, User

# A card, and its deck when the person can read it. Otherwise not even its name is shown.
type CardAlone = tuple[Card, Deck | None]


@dataclass(frozen=True)
class Reach:
    """Everything that was given to a person, read once. A list and a single object go through
    it alike: the rules exist only here."""

    decks: dict[UUID, Path] = field(default_factory=dict)
    cards: dict[UUID, Path] = field(default_factory=dict)
    labels: dict[UUID, Path] = field(default_factory=dict)
    # What was given to their address and that they have not opened yet.
    invited: frozenset[UUID] = frozenset()
    # The public decks: read by any account, listed only once added (D-46).
    public: frozenset[UUID] = frozenset()


def reach_of(session: Session, person: UUID | None, *, without: UUID | None = None) -> Reach:
    """`without`: as if this right had not been given."""
    if person is None:
        return Reach()
    now = clock.now()
    invitations = store.invitations_to(session, person, now)
    account = account_store.is_account(session, person)
    public = catalog_store.published_ids(session) if account else set()
    reach = Reach(
        invited=frozenset(
            invitation.deck_id or invitation.card_id or invitation.label_id
            for invitation in invitations
        ),
        public=frozenset(public),
    )
    if account:
        added, _ = review_store.chosen_decks(session, person)
        # Made private "later": those who had added it keep it until then (D-72).
        for deck_id in (added & public) | catalog_store.in_grace(session, added - public, now):
            _add(reach.decks, deck_id, Path(Right.READ, Origin.PUBLIC))
    for label in store.shared_labels_of(session, person, now):
        _add(reach.labels, label, Path(Right.CREATE, Origin.CREATOR))
    for grant in store.grants_to(session, person):
        if grant.id != without:
            _add_given(reach, grant, Origin.GROUP if grant.group_id else Origin.DIRECT)
    for invitation in invitations:
        _add_given(reach, invitation, Origin.INVITATION)
    for link in link_store.links_of(session, person, now):
        paths = reach.decks if link.deck_id else reach.labels
        _add(paths, link.deck_id or link.label_id, Path(Right.READ, Origin.LINK))
    if reach.labels:
        for item in store.items_in(session, reach.labels):
            path = through_folder(reach.labels[item.label_id], item.label_id)
            if item.deck_id:
                _add(reach.decks, item.deck_id, path)
            else:
                _add(reach.cards, item.card_id, path)
    return reach


def deck_path(person: UUID | None, deck: Deck, reach: Reach) -> Path | None:
    created = person is not None and deck.creator_id == person
    path = Path(Right.CREATE, Origin.CREATOR) if created else reach.decks.get(deck.id)
    if path is None and deck.id in reach.public:
        path = Path(Right.READ, Origin.PUBLIC)
    return _until_erased(path, deck)


def card_path(person: UUID | None, card: Card, deck: Deck, reach: Reach) -> Path | None:
    """The creator of a card keeps it even without the deck any more (D-21)."""
    if person is not None and card.creator_id == person:
        return _until_erased(Path(Right.CREATE, Origin.CREATOR), deck)
    on_deck = deck_path(person, deck, reach)
    found = best([reach.cards.get(card.id), through_deck(on_deck, deck.id) if on_deck else None])
    return _until_erased(found, deck)


def _until_erased(path: Path | None, deck: Deck) -> Path | None:
    """A deleted deck can only be read, then it is as if it were gone (D-56)."""
    if path is None or deck.erase_at is None:
        return path
    return replace(path, right=Right.READ) if clock.now() < deck.erase_at else None


def label_path(person: UUID | None, label: Label, reach: Reach) -> Path | None:
    created = person is not None and label.creator_id == person
    return Path(Right.CREATE, Origin.CREATOR) if created else reach.labels.get(label.id)


def reachable_decks(session: Session, person: UUID | None) -> dict[Deck, Path]:
    """The newest first. Without what is only in their trash."""
    if person is None:
        return {}
    reach = reach_of(session, person)
    decks = deck_store.decks_among_or_by(session, reach.decks, person)
    return {
        deck: path for deck in decks if not deck.kept and (path := deck_path(person, deck, reach))
    }


def readable_decks_among(
    session: Session, person: UUID | None, deck_ids: Iterable[UUID]
) -> dict[UUID, Deck]:
    reach = reach_of(session, person)
    decks = deck_store.find_decks(session, list(deck_ids))
    return {deck.id: deck for deck in decks if deck_path(person, deck, reach)}


def readable_cards_among(
    session: Session, person: UUID | None, card_ids: Iterable[UUID]
) -> list[CardAlone]:
    """In order of creation."""
    reach = reach_of(session, person)
    cards = deck_store.find_cards(session, list(card_ids))
    ids = {card.deck_id for card in cards.values()}
    decks = {deck.id: deck for deck in deck_store.find_decks(session, list(ids))}
    readable = {deck.id for deck in decks.values() if deck_path(person, deck, reach)}
    return [
        (card, decks[card.deck_id] if card.deck_id in readable else None)
        for _, card in sorted(cards.items())
        if card_path(person, card, decks[card.deck_id], reach)
    ]


def readable_labels_among(
    session: Session, person: UUID, label_ids: Iterable[UUID]
) -> dict[UUID, Label]:
    reach = reach_of(session, person)
    return {
        label.id: label
        for label in store.find_labels(session, list(label_ids))
        if label.kind == OBJECTS and label_path(person, label, reach)
    }


def persons_on(session: Session, target: Target, deck: Deck | None = None) -> dict[UUID, Path]:
    """Everyone who reaches an object, with their highest right. `deck`: the one of a card.
    An invitation that was not opened does not count."""
    found: dict[UUID, Path] = {target.creator_id: Path(Right.CREATE, Origin.CREATOR)}
    grants = store.grants_on(session, target)
    members = store.members_of(session, {grant.group_id for grant in grants if grant.group_id})
    for grant in grants:
        if grant.group_id:
            for person in members.get(grant.group_id, ()):
                _add(found, person, Path(Right(grant.right), Origin.GROUP, grant.group_id))
        else:
            _add(found, grant.user_id, Path(Right(grant.right), Origin.DIRECT))
    if isinstance(target, Label):
        return found
    for folder in store.folders_of(session, target, clock.now()):
        for person, path in persons_on(session, folder).items():
            _add(found, person, through_folder(path, folder.id))
    if deck:
        for person, path in persons_on(session, deck).items():
            _add(found, person, through_deck(path, deck.id))
    of = deck or target
    if of.erase_at:
        kept = {person: _until_erased(path, of) for person, path in found.items()}
        return {person: path for person, path in kept.items() if path}
    return found


def cards_alone(session: Session, person: UUID) -> list[Card]:
    """The cards given one by one, whose deck stays out of reach (D-53)."""
    given = readable_cards_among(session, person, reach_of(session, person).cards)
    return [card for card, deck in given if deck is None and card.creator_id != person]


def readable_deck(
    session: Session, person: UUID | None, deck_id: UUID, at_least: Right = Right.READ
) -> Deck:
    return reached_deck(session, person, deck_id, at_least)[0]


def reached_deck(
    session: Session, person: UUID | None, deck_id: UUID, at_least: Right = Right.READ
) -> tuple[Deck, Path]:
    """Same refusal for a deck that does not exist and for one that is not theirs, so that
    nobody learns which identifiers are in use."""
    deck = deck_store.find_deck(session, deck_id)
    path = deck and deck_path(person, deck, reach_of(session, person))
    if not path:
        raise NotFound("deck_not_found")
    return deck, _enough(path, at_least)


def readable_card(
    session: Session, person: UUID | None, card_id: UUID, at_least: Right = Right.READ
) -> tuple[Card, Deck]:
    card, deck, _ = reached_card(session, person, card_id, at_least)
    return card, deck


def reached_card(
    session: Session, person: UUID | None, card_id: UUID, at_least: Right = Right.READ
) -> tuple[Card, Deck, Path]:
    card = deck_store.find_card(session, card_id)
    deck = card and deck_store.find_deck(session, card.deck_id)
    path = deck and card_path(person, card, deck, reach_of(session, person))
    if not path:
        raise NotFound("card_not_found")
    return card, deck, _enough(path, at_least)


def reached_label(
    session: Session, person: UUID | None, label_id: UUID, at_least: Right = Right.READ
) -> tuple[Label, Path]:
    """A tag of one's own, or a folder."""
    found = store.find_labels(session, [label_id])
    label = found[0] if found and found[0].kind == OBJECTS else None
    path = label and label_path(person, label, reach_of(session, person))
    if not path:
        raise NotFound("label_not_found")
    return label, _enough(path, at_least)


def _enough(path: Path, at_least: Right) -> Path:
    if path.right < at_least:
        raise Forbidden
    return path


def _add_given(reach: Reach, given: Grant | Invitation, origin: Origin) -> None:
    group = given.group_id if isinstance(given, Grant) else None
    path = Path(Right(given.right), origin, group) if group else Path(Right(given.right), origin)
    if given.deck_id:
        _add(reach.decks, given.deck_id, path)
    elif given.card_id:
        _add(reach.cards, given.card_id, path)
    else:
        _add(reach.labels, given.label_id, path)


def _add(paths: dict[UUID, Path], key: UUID, path: Path) -> None:
    paths[key] = best([paths.get(key), path])


def require_account(session: Session, person: UUID | None) -> User:
    """Sharing, publishing and the rest need an account, not only a session (D-45)."""
    found = account_store.find_person(session, person) if person else None
    if found is None or found.kind != account_store.ACCOUNT:
        raise AccountRequired
    return found
