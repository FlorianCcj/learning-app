"""Class tracking (D-108, D-115, D-139). Only an owner who declared teaching the group sees it,
never a moderator. Each member's progress is shared by default and they can stop at any time.
Only the decks given to the group, only states: never a grade."""

from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.domain.review.history import counts_at, weeks
from learning_app_api.domain.review.session import Counts
from learning_app_api.services.access import require_account
from learning_app_api.services.context import Context, Forbidden, NotFound
from learning_app_api.services.decks import among_reviewed
from learning_app_api.services.groups import Role, full_name, role_of
from learning_app_api.services.notifications import Opens, notify
from learning_app_api.services.review import person_cards, rules_of
from learning_app_api.store import access as access_store
from learning_app_api.store import class_tracking as store
from learning_app_api.store import decks as deck_store
from learning_app_api.store import groups as group_store
from learning_app_api.store.tables import Deck, Label, Membership, User

# A year of weeks: the history of ratings is not kept longer (D-138).
MOST_WEEKS = 53


@dataclass(frozen=True)
class Progress:
    cards: int
    new: int
    fragile: int
    known: int


@dataclass(frozen=True)
class DeckLine:
    deck_id: UUID
    name: str
    # In the person's reviews (D-50).
    added: bool
    progress: Progress
    last_review: date | None


@dataclass(frozen=True)
class StudentLine:
    membership_id: UUID
    pseudonym: str
    # Only if they chose to show it (D-96).
    name: str | None
    # False: "does not share", and nothing else of them.
    sharing: bool
    decks: list[DeckLine]
    progress: Progress | None
    last_review: date | None


@dataclass(frozen=True)
class GroupDeck:
    id: UUID
    name: str


@dataclass(frozen=True)
class Tracking:
    decks: list[GroupDeck]
    students: list[StudentLine]
    # Among the students shown, those who do not share: not in the totals.
    not_sharing: int
    progress: Progress


@dataclass(frozen=True)
class Week:
    at: datetime
    progress: Progress


@dataclass(frozen=True)
class Filters:
    # In the pseudonym, or in the name that the student shows.
    text: str = ""
    deck_id: UUID | None = None
    added: bool | None = None
    # Percentage of known cards, strictly under.
    known_below: int | None = None


def declare_teaching(
    context: Context, person: UUID | None, group_id: UUID, teaching: bool, *, now: datetime
) -> None:
    """By an owner, never checked by the app. Members are told, always (D-79, D-108)."""
    with context.database.write() as session:
        me = require_account(session, person)
        group = _owned(session, me.id, group_id)
        if not teaching:
            store.withdraw(session, group.id, me.id)
            return
        if store.declare(session, group.id, me.id, now):
            members = [user.id for _, user in group_store.members_of(session, group.id)]
            notify(
                session,
                members,
                NotificationKind.CLASS_TRACKING_STARTED,
                actor=me.id,
                target=(Opens.GROUP, group.id),
                now=now,
                name=group.name,
            )


def share_progress(
    context: Context, person: UUID | None, group_id: UUID, share: bool, *, now: datetime
) -> None:
    """Group by group, at any time (D-115)."""
    with context.database.write() as session:
        membership = group_store.find_membership(session, group_id, person) if person else None
        if membership is None or person is None:
            raise NotFound("group_not_found")
        store.set_sharing(session, group_id, person, share, now)


def teachers_of(session: Session, group_id: UUID) -> list[str]:
    """Who sees the tracking: told to members and to whoever is about to enter (CA-77)."""
    names = access_store.pseudonyms(session, store.teachers_of(session, group_id))
    return sorted(names.values())


def is_sharing(session: Session, group_id: UUID, person: UUID) -> bool:
    return person not in store.stopped_in(session, group_id)


def read_tracking(
    context: Context, person: UUID | None, group_id: UUID, filters: Filters, *, now: datetime
) -> Tracking:
    with context.database.read() as session:
        group = _taught(session, person, group_id)
        decks = store.group_decks(session, group.id)
        stopped = store.stopped_in(session, group.id)
        lines = [
            _line(context, session, membership, user, decks, user.id not in stopped, now)
            for membership, user in group_store.members_of(session, group.id)
        ]
        shown = [line for line in lines if _kept(line, filters)]
        sharing = [line.progress for line in shown if line.progress]
        return Tracking(
            [GroupDeck(deck.id, deck.name) for deck in decks],
            sorted(shown, key=lambda line: line.pseudonym.casefold()),
            sum(not line.sharing for line in shown),
            _sum(sharing),
        )


def student_weeks(
    context: Context, person: UUID | None, group_id: UUID, membership_id: UUID, *, now: datetime
) -> list[Week]:
    """Since they entered the group, where they were told: nothing before (CA-103)."""
    with context.database.read() as session:
        group = _taught(session, person, group_id)
        membership = group_store.find_membership_by_id(session, membership_id)
        if membership is None or membership.group_id != group.id:
            raise NotFound("member_not_found")
        if membership.user_id in store.stopped_in(session, group.id):
            raise NotFound("progress_not_shared")
        decks = store.group_decks(session, group.id)
        cards = person_cards(session, membership.user_id, decks)
        history = store.history_of(session, membership.user_id, [deck.id for deck in decks])
        rules = rules_of(context)
        return [
            Week(at, _progress(counts_at(cards.progress, cards.failed, history, at, rules)))
            for at in weeks(membership.joined_at, now, most=MOST_WEEKS)
        ]


def my_line(
    context: Context, person: UUID | None, group_id: UUID, *, now: datetime
) -> StudentLine | None:
    """What the teacher sees of me: nothing if nobody teaches the group (D-108)."""
    with context.database.read() as session:
        membership = group_store.find_membership(session, group_id, person) if person else None
        if membership is None or person is None:
            raise NotFound("group_not_found")
        if not store.teachers_of(session, group_id):
            return None
        me = session.get_one(User, person)
        decks = store.group_decks(session, group_id)
        return _line(
            context, session, membership, me, decks, is_sharing(session, group_id, person), now
        )


def _line(
    context: Context,
    session: Session,
    membership: Membership,
    user: User,
    decks: list[Deck],
    sharing: bool,
    now: datetime,
) -> StudentLine:
    name = full_name(user) if membership.show_name else None
    if not sharing:
        return StudentLine(membership.id, user.pseudonym or "", name, False, [], None, None)
    cards = person_cards(session, user.id, decks)
    added = {deck.id for deck in among_reviewed(session, user.id, decks)}
    of_deck = {
        card: deck for card, deck, _ in deck_store.outlines(session, [d.id for d in decks], [])
    }
    rules = rules_of(context)
    lines = []
    for deck in decks:
        mine = {key: p for key, p in cards.progress.items() if of_deck.get(key[0]) == deck.id}
        counts = counts_at(mine, cards.failed, {}, now, rules)
        last = max((p.reviewed_on for p in mine.values() if p), default=None)
        lines.append(DeckLine(deck.id, deck.name, deck.id in added, _progress(counts), last))
    last_review = max((line.last_review for line in lines if line.last_review), default=None)
    return StudentLine(
        membership.id,
        user.pseudonym or "",
        name,
        True,
        lines,
        _sum([line.progress for line in lines]),
        last_review,
    )


def _kept(line: StudentLine, filters: Filters) -> bool:
    """The filters add up (CA-78). The text looks only at what the teacher can see."""
    text = filters.text.strip().casefold()
    if text and text not in line.pseudonym.casefold() and text not in (line.name or "").casefold():
        return False
    if not line.sharing:
        return filters.deck_id is None and filters.added is None and filters.known_below is None
    decks = [d for d in line.decks if filters.deck_id is None or d.deck_id == filters.deck_id]
    if filters.added is not None and not any(d.added == filters.added for d in decks):
        return False
    if filters.known_below is not None:
        progress = _sum([d.progress for d in decks])
        if not progress.cards or progress.known * 100 >= filters.known_below * progress.cards:
            return False
    return True


def _progress(counts: Counts) -> Progress:
    return Progress(
        counts.new + counts.fragile + counts.known, counts.new, counts.fragile, counts.known
    )


def _sum(found: list[Progress]) -> Progress:
    return Progress(
        sum(p.cards for p in found),
        sum(p.new for p in found),
        sum(p.fragile for p in found),
        sum(p.known for p in found),
    )


def _owned(session: Session, person: UUID, group_id: UUID) -> Label:
    group = group_store.find_group(session, group_id)
    role = role_of(session, person, group)
    if group is None or role is None:
        raise NotFound("group_not_found")
    if role is not Role.OWNER:
        raise Forbidden
    return group


def _taught(session: Session, person: UUID | None, group_id: UUID) -> Label:
    """A moderator, or an owner who did not declare teaching, sees nothing (CA-76)."""
    group = group_store.find_group(session, group_id)
    role = role_of(session, person, group)
    if group is None or role is None or person is None:
        raise NotFound("group_not_found")
    if person not in store.teachers_of(session, group.id):
        raise Forbidden
    return group
