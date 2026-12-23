"""Giving a right to someone, and taking it back (D-39, D-53, D-62 to D-64)."""

from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.access.right import (
    Origin,
    Path,
    Right,
    can_give,
    can_take_back,
    through_deck,
    through_folder,
)
from learning_app_api.domain.accounts import clean_email, looks_like_email
from learning_app_api.domain.notifications.kinds import NotificationKind
from learning_app_api.services import clock
from learning_app_api.services.access import (
    card_path,
    deck_path,
    label_path,
    persons_on,
    reach_of,
    reached_card,
    reached_deck,
    reached_label,
    readable_decks_among,
    require_account,
)
from learning_app_api.services.context import Context, Forbidden, NotFound, Refused
from learning_app_api.services.notifications import named, notify, tell_share
from learning_app_api.store import access as store
from learning_app_api.store import accounts as account_store
from learning_app_api.store import decks as deck_store
from learning_app_api.store import groups as group_store
from learning_app_api.store import labels as label_store
from learning_app_api.store.access import Target
from learning_app_api.store.tables import Card, Deck, Grant, Invitation, Label


class TargetKind(StrEnum):
    DECK = "deck"
    CARD = "card"
    LABEL = "label"


@dataclass(frozen=True)
class Access:
    """Someone who reaches the object, and how."""

    # None: nothing to take back here, the right comes from elsewhere.
    id: UUID | None
    # None: an invitation sent by someone else (D-64).
    name: str | None
    right: Right
    origin: Origin
    # The name of the folder or of the deck it comes from.
    via: str | None
    is_me: bool
    given_by_me: bool
    # The person who asks can take it back.
    removable: bool
    # Until when an invitation can be opened.
    expires_at: datetime | None = None
    # The name of the group whose members it reaches, instead of a person.
    group: str | None = None
    # The folder that holds the object and gives this access: who manages the object can take it
    # out, even without reaching the folder (#44).
    folder_id: UUID | None = None


@dataclass(frozen=True)
class Accesses:
    entries: list[Access]
    # The rights that the person who asks can give.
    giveable: list[Right]


def list_accesses(
    context: Context, person: UUID | None, kind: TargetKind, target_id: UUID
) -> Accesses:
    """For those who manage the object only: it says who is who."""
    with context.database.read() as session:
        target, mine = reached(session, person, kind, target_id, Right.MANAGE)
        entries = _entries(session, person, target, mine.right)
        deck = isinstance(target, Card) and deck_store.find_deck(session, target.deck_id)
        # Who reaches the deck is said to those who do too.
        if deck and readable_decks_among(session, person, [deck.id]):
            entries += [
                _through_deck(entry, deck)
                for entry in _entries(session, person, deck, Right.READ)
                if entry.name is None or entry.name not in {found.name for found in entries}
            ]
        return Accesses(entries, [right for right in Right if can_give(mine.right, right)])


def share(
    context: Context,
    person: UUID | None,
    kind: TargetKind,
    target_id: UUID,
    to: str,
    right: Right,
    *,
    now: datetime,
) -> None:
    """To a pseudonym. Where the addresses are proven, also to an address (D-163), with or without
    an account: the answer is the same, so that it does not tell who has one (D-62)."""
    with context.database.write() as session:
        me = require_account(session, person)
        target, mine = reached(session, person, kind, target_id, Right.MANAGE)
        if not can_give(mine.right, right):
            raise Forbidden
        # Before anyone is looked for: the answer cannot depend on whose address it is.
        if looks_like_email(to) and not context.settings.share_by_address:
            raise Refused("share_needs_pseudonym")
        if isinstance(target, Label) and not store.is_shared(session, target, now):
            check_content(session, person, target)
        if looks_like_email(to):
            email = clean_email(to)
            if email == me.email:
                raise Refused("share_with_self")
            expires_at = now + timedelta(days=context.settings.invitation_days)
            store.invite(session, target, email, right, by=me.id, now=now, expires_at=expires_at)
            # Whether there is an account is never told to whoever shares.
            for known in account_store.find_by_email(session, email):
                tell_share(session, known, target, right, actor=me.id, now=now)
            return
        found = account_store.find_by_pseudonym(session, to)
        if found is None:
            raise Refused("person_unknown")
        if found.id == me.id:
            raise Refused("share_with_self")
        if found.id == target.creator_id:
            raise Refused("share_with_creator")
        held = store.find_grant_of(session, target, found.id)
        if held and right < held.right and not can_take_back(mine.right, Right(held.right)):
            raise Forbidden
        if held is None or held.right != right:
            store.grant(session, target, found.id, right, by=me.id, now=now)
            if held is None or held.right < right:
                tell_share(session, found.id, target, right, actor=me.id, now=now)


def share_with_group(
    context: Context,
    person: UUID | None,
    kind: TargetKind,
    target_id: UUID,
    group_id: UUID,
    right: Right,
    *,
    now: datetime,
) -> None:
    """By who manages the object and is responsible for the group: being a member is not
    enough (D-68, CA-47). Moderating gives no right on the object itself (D-39, CA-46)."""
    with context.database.write() as session:
        me = require_account(session, person)
        target, mine = reached(session, person, kind, target_id, Right.MANAGE)
        if not can_give(mine.right, right):
            raise Forbidden
        group = group_store.find_group(session, group_id)
        membership = group and group_store.find_membership(session, group_id, me.id)
        if group is None or (group.creator_id != me.id and membership is None):
            raise NotFound("group_not_found")
        if group.creator_id != me.id and not membership.moderator:
            raise Forbidden
        if isinstance(target, Label) and not store.is_shared(session, target, now):
            check_content(session, person, target)
        held = store.find_group_grant(session, target, group_id)
        if held and right < held.right and not can_take_back(mine.right, Right(held.right)):
            raise Forbidden
        store.grant_group(session, target, group_id, right, by=me.id, now=now)
        if held is None or held.right < right:
            members = store.members_of(session, [group_id]).get(group_id, [])
            for member in members:
                if member != target.creator_id:
                    tell_share(session, member, target, right, actor=me.id, now=now)


def revoke(context: Context, person: UUID | None, access_id: UUID, *, now: datetime) -> None:
    """Takes back a right or an invitation, or leaves what was shared with oneself."""
    with context.database.write() as session:
        given = _removable(session, person, access_id)
        target = store.target_of(session, given)
        store.delete_row(session, given)
        if isinstance(target, Label) and not store.is_shared(session, target, now):
            take_out_others(session, target)
        persons = (
            store.members_of(session, [given.group_id]).get(given.group_id, [])
            if isinstance(given, Grant) and given.group_id
            else [given.user_id]
            if isinstance(given, Grant)
            else []
        )
        lost = [someone for someone in persons if not _path_to(session, someone, target)]
        if lost:
            name = named(target)
            notify(
                session,
                lost,
                NotificationKind.ACCESS_LOST,
                actor=person,
                now=now,
                name=name,
            )


def right_left(
    context: Context, person: UUID | None, access_id: UUID
) -> tuple[Right, Origin, str | None] | None:
    """What someone would still have without this right, and where from (D-62)."""
    with context.database.read() as session:
        given = _removable(session, person, access_id)
        if isinstance(given, Invitation) or given.group_id:
            return None
        target = store.target_of(session, given)
        path = _path_to(session, given.user_id, target, without=given.id)
        return path and (path.right, path.origin, _name_of(session, person, path))


def known_persons(context: Context, person: UUID | None) -> list[str]:
    """To suggest the persons to whom I already gave something. There is no directory (D-63)."""
    if person is None:
        return []
    with context.database.read() as session:
        return store.known_to(session, person)


def accept_invitation(session: Session, person: UUID, target: Target, *, now: datetime) -> None:
    """The person opens the object: their pseudonym replaces the address (D-64)."""
    for invitation in store.invitations_to(session, person, now):
        if target.id in (invitation.deck_id, invitation.card_id, invitation.label_id):
            held = store.find_grant_of(session, target, person)
            if target.creator_id != person and (held is None or held.right < invitation.right):
                store.grant(
                    session,
                    target,
                    person,
                    Right(invitation.right),
                    by=invitation.invited_by,
                    now=invitation.created_at,
                )
            store.delete_row(session, invitation)


def delete_old_invitations(context: Context, now: datetime) -> int:
    with context.database.write() as session:
        labels = store.labels_with_old_invitations(session, now)
        deleted = store.delete_invitations(session, now)
        for label in labels:
            if not store.is_shared(session, label, now):
                take_out_others(session, label)
        return deleted


def tell_lost(session: Session, label: Label, actor: UUID, *, now: datetime) -> None:
    notify(
        session,
        persons_on(session, label).keys(),
        NotificationKind.ACCESS_LOST,
        actor=actor,
        now=now,
        name=label.name,
    )


def take_out_others(session: Session, label: Label) -> None:
    """Nobody else has a right on it any more: a tag only holds what its creator put there."""
    label_store.remove_items_of_others(session, label)


def check_content(session: Session, person: UUID, label: Label) -> None:
    """A tag can be on decks of others. Sharing it must not give access to those (D-39)."""
    deck_ids, card_ids = label_store.items_of(session, label.id)
    reach = reach_of(session, person)
    decks = {deck.id: deck for deck in deck_store.find_decks(session, deck_ids)}
    cards = deck_store.find_cards(session, card_ids)
    of_cards = deck_store.find_decks(session, list({card.deck_id for card in cards.values()}))
    by_id = {deck.id: deck for deck in of_cards}
    paths = {
        **{deck: deck_path(person, deck, reach) for deck in decks.values()},
        **{card: card_path(person, card, by_id[card.deck_id], reach) for card in cards.values()},
    }
    for found, path in paths.items():
        if path is None:
            # Out of reach, so not even shown: it leaves the tag rather than being shared.
            label_store.remove_items(session, [label.id], found)
        elif path.right < Right.MANAGE and found.creator_id != person:
            # A deck being deleted can only be read, but it is still its creator's (#43).
            raise Refused("label_holds_others")


def reached(
    session: Session, person: UUID | None, kind: TargetKind, target_id: UUID, at_least: Right
) -> tuple[Target, Path]:
    if kind is TargetKind.DECK:
        return reached_deck(session, person, target_id, at_least)
    if kind is TargetKind.LABEL:
        return reached_label(session, person, target_id, at_least)
    card, _, path = reached_card(session, person, target_id, at_least)
    return card, path


def _path_to(
    session: Session, person: UUID | None, target: Target, *, without: UUID | None = None
) -> Path | None:
    reach = reach_of(session, person, without=without)
    if isinstance(target, Deck):
        return deck_path(person, target, reach)
    if isinstance(target, Label):
        return label_path(person, target, reach)
    return card_path(person, target, deck_store.find_deck(session, target.deck_id), reach)


def _removable(session: Session, person: UUID | None, access_id: UUID) -> Grant | Invitation:
    given = store.find_grant(session, access_id) or store.find_invitation(session, access_id)
    mine = given and _path_to(session, person, store.target_of(session, given))
    if not mine:
        raise NotFound("access_not_found")
    if isinstance(given, Grant) and given.user_id == person:
        return given
    if not can_take_back(mine.right, Right(given.right)):
        raise Forbidden
    return given


def _entries(session: Session, person: UUID | None, target: Target, mine: Right) -> list[Access]:
    """The creator first, then the rights given on the object, then through folders."""
    now = clock.now()
    grants = store.grants_on(session, target)
    folders = [] if isinstance(target, Label) else store.folders_of(session, target, now)
    by_folder = {folder: store.grants_on(session, folder) for folder in folders}
    names = store.pseudonyms(
        session,
        {
            target.creator_id,
            *(folder.creator_id for folder in folders),
            *(grant.user_id for grant in [*grants, *(g for gs in by_folder.values() for g in gs)]),
        },
    )

    def entry(
        user: UUID | None, right: Right, origin: Origin, given: Grant | None = None, via=None
    ) -> Access:
        mine_to_leave = given is not None and user == person
        return Access(
            id=given.id if given else None,
            name=names.get(user),
            right=right,
            origin=origin,
            via=via,
            is_me=user == person,
            given_by_me=given is not None and given.granted_by == person,
            removable=given is not None and (mine_to_leave or can_take_back(mine, right)),
        )

    groups = {
        group.id: group.name
        for group in store.find_labels(
            session,
            [
                g.group_id
                for g in [*grants, *(g for gs in by_folder.values() for g in gs)]
                if g.group_id
            ],
        )
    }

    def of_group(grant: Grant, path: Path, via: str | None, given: Grant | None) -> Access:
        return Access(
            id=given.id if given else None,
            name=None,
            right=path.right,
            origin=path.origin,
            via=via,
            is_me=False,
            given_by_me=given is not None and given.granted_by == person,
            removable=given is not None and can_take_back(mine, path.right),
            group=groups.get(grant.group_id),
        )

    found = [entry(target.creator_id, Right.CREATE, Origin.CREATOR)]
    found += [
        of_group(grant, Path(Right(grant.right), Origin.GROUP), None, grant)
        if grant.group_id
        else entry(grant.user_id, Right(grant.right), Origin.DIRECT, grant)
        for grant in grants
    ]
    found += [
        Access(
            id=invitation.id,
            name=invitation.email if invitation.invited_by == person else None,
            right=Right(invitation.right),
            origin=Origin.INVITATION,
            via=None,
            is_me=False,
            given_by_me=invitation.invited_by == person,
            removable=can_take_back(mine, Right(invitation.right)),
            expires_at=invitation.expires_at,
        )
        for invitation in store.invitations_on(session, target, now)
    ]
    for folder, given in by_folder.items():
        for grant in given:
            if grant.group_id:
                path = through_folder(Path(Right(grant.right), Origin.DIRECT), folder.id)
                access = of_group(grant, path, folder.name, None)
                found.append(replace(access, folder_id=folder.id))
        # Open to a link or an invitation only: it is shown all the same, to be taken out of (#44).
        alone = not given
        given = [grant for grant in given if grant.user_id]
        held = [(folder.creator_id, Right.CREATE), *((g.user_id, Right(g.right)) for g in given)]
        for user, right in held:
            if user != target.creator_id or alone:
                path = through_folder(Path(right, Origin.DIRECT), folder.id)
                access = entry(user, path.right, path.origin, via=folder.name)
                found.append(replace(access, folder_id=folder.id))
    return found


def _through_deck(entry: Access, deck: Deck) -> Access:
    path = through_deck(Path(entry.right, entry.origin), deck.id)
    return replace(
        entry,
        id=None,
        right=path.right,
        origin=path.origin,
        via=entry.via or deck.name,
        removable=False,
        expires_at=None,
        folder_id=None,
    )


def _name_of(session: Session, person: UUID, path: Path) -> str | None:
    if path.origin is Origin.DECK:
        deck = readable_decks_among(session, person, [path.via]).get(path.via)
        return deck and deck.name
    if path.origin in (Origin.FOLDER, Origin.GROUP):
        return store.label_name(session, path.via)
    return None
