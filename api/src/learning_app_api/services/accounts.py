"""Accounts: signing in, the first time included, and what others see of a person."""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy.orm import Session

from learning_app_api.domain.accounts import (
    Identity,
    PasswordRefused,
    clean_email,
    clean_password,
    clean_pseudonym,
    looks_like_email,
    pseudonym_key,
    sign_in_key,
)
from learning_app_api.domain.cards.text import clean_line
from learning_app_api.services.access import require_account
from learning_app_api.services.administrators import is_admin
from learning_app_api.services.context import Context, Refused
from learning_app_api.services.limits import (
    count_password_check,
    count_sign_in,
    forget_password_checks,
    forget_sign_in,
)
from learning_app_api.services.notifications import count_unread, tell_waiting_shares
from learning_app_api.services.passwords import hash_password, matches
from learning_app_api.services.recovery_codes import RecoveryCodes, give_codes, opens, read_codes
from learning_app_api.services.sessions import open_session
from learning_app_api.services.text import accepted
from learning_app_api.store import account_deletions as deletion_store
from learning_app_api.store import accounts as store
from learning_app_api.store import sessions as session_store
from learning_app_api.store.accounts import ACCOUNT, GUEST
from learning_app_api.store.tables import User

PERSON_NAME_MAX_CHARS = 100
# How long someone who came back just in time is told about it.
REMINDER = timedelta(days=1)
# AUTH_MODE=off: the only person there is (D-85).
TEST_PERSON = Identity("auth-off", "test@example.com")


@dataclass(frozen=True)
class SignedIn:
    token: str
    # From the session without an account, if there was one.
    added_decks: int
    # Only when they are new. Never printed: an object can end up in the logs.
    recovery_codes: tuple[str, ...] = field(default=(), repr=False)


@dataclass(frozen=True)
class GuestLimits:
    card_count: int
    card_limit: int
    inactivity_days: int
    # They came back shortly before everything was deleted (D-77).
    nearly_deleted: bool


@dataclass(frozen=True)
class Profile:
    """Of the person who asks: nobody else gets it."""

    pseudonym: str
    email: str
    first_name: str | None
    last_name: str | None
    unread_notifications: int
    admin: bool = False
    # The account is being deleted: this is the day it will be erased (D-80).
    erase_at: datetime | None = None
    # In production every account has one (D-159); one that the fake Google opens does not.
    has_password: bool = True


def sign_in(
    context: Context, identity: Identity, *, visitor: UUID | None, now: datetime
) -> SignedIn | None:
    """None when there is no account yet: nothing is written before the age is declared and the
    pseudonym chosen (D-89)."""
    with context.database.write() as session:
        account = store.find_by_google_id(session, identity.google_id)
        if account is None:
            return None
        # An address serves one account (D-159). Taken by another one, the old one stays: refusing
        # would close the door to someone who can do nothing about it.
        if not store.is_email_taken(session, identity.email, holder=account.id):
            account.email = identity.email
        return _enter(session, account, visitor, now)


def create_account(
    context: Context,
    identity: Identity,
    *,
    visitor: UUID | None,
    age_declared: bool,
    pseudonym: str,
    first_name: str,
    last_name: str,
    now: datetime,
) -> SignedIn:
    if not age_declared:
        raise Refused("age_not_declared", limit=context.settings.min_age)
    with context.database.write() as session:
        account = store.find_by_google_id(session, identity.google_id)
        if account is None:
            name = free_pseudonym(context, session, pseudonym)
            _refuse_taken_email(session, identity.email)
            account = store.add_account(
                session,
                name,
                identity.email,
                google_id=identity.google_id,
                first_name=_optional_name("first_name", first_name),
                last_name=_optional_name("last_name", last_name),
                now=now,
            )
            tell_waiting_shares(session, account.id, now=now)
        return _enter(session, account, visitor, now)


def sign_up(
    context: Context,
    *,
    visitor: UUID | None,
    age_declared: bool,
    pseudonym: str,
    email: str,
    password: str,
    now: datetime,
) -> SignedIn:
    """Creates an account that opens with a password (D-159). Nothing is told to it: nobody proved
    that the address is theirs (D-163)."""
    settings = context.settings
    if not age_declared:
        raise Refused("age_not_declared", limit=settings.min_age)
    _well_formed_pseudonym(context, pseudonym)
    if not looks_like_email(email):
        raise Refused("email_invalid")
    email = clean_email(email)
    password = _well_formed_password(context, password)
    # Slow: before the transaction, where everyone would wait for it.
    fingerprint = hash_password(password)
    with context.database.write() as session:
        name = free_pseudonym(context, session, pseudonym)
        _refuse_taken_email(session, email)
        account = store.add_account(session, name, email, password_hash=fingerprint, now=now)
        codes = give_codes(context, session, account.id)
        return _enter(session, account, visitor, now, codes)


def sign_in_with_password(
    context: Context, *, identifier: str, password: str, visitor: UUID | None, now: datetime
) -> SignedIn:
    """With the pseudonym or the address (D-159). An unknown account, one without a password and a
    wrong password get the same answer, after the same work."""
    key = sign_in_key(identifier)
    # First, and kept whatever happens next.
    count_sign_in(context, key, now=now)
    with context.database.read() as session:
        found = store.find_by_sign_in_key(session, key)
        person, fingerprint = (found.id, found.password_hash) if found else (None, None)
    # Outside any transaction: it is slow.
    if not matches(password, fingerprint):
        raise Refused("sign_in_wrong")
    with context.database.write() as session:
        account = store.find_person(session, person)
        if account is None or account.password_hash != fingerprint:
            # Erased, or another password, since it was read.
            raise Refused("sign_in_wrong")
        forget_sign_in(context, session, key)
        return _enter(session, account, visitor, now)


def change_password(
    context: Context, person: UUID | None, *, current: str, new: str, now: datetime
) -> str:
    """The session that replaces the one of this device; all the others are over (D-160)."""
    # First: a mistake there does not cost an attempt.
    new = _well_formed_password(context, new)
    fingerprint = confirm_password(context, person, current, now=now)
    # Slow: before the transaction, where everyone would wait for it.
    replacement = hash_password(new)
    with context.database.write() as session:
        account = confirmed_account(context, session, person, fingerprint)
        _set_password(context, session, account, replacement)
        # A new one here too: whoever knows the password maybe has the session as well.
        return open_session(session, account, now=now)


def recover_account(
    context: Context,
    *,
    identifier: str,
    code: str,
    new: str,
    visitor: UUID | None,
    now: datetime,
) -> SignedIn:
    """A recovery code opens the account, with another password and other codes (D-160). Every
    refusal is the same, after the same work: nobody learns which accounts exist (D-159)."""
    # First: a mistake there does not cost the code.
    new = _well_formed_password(context, new)
    # Slow, so before the transaction; and for everyone, whatever the identifier and the code.
    replacement = hash_password(new)
    key = sign_in_key(identifier)
    # Checked and replaced in one transaction: the same code sent twice at once works once.
    with context.database.write() as session:
        found = store.find_with_codes(session, key)
        if found is None or not opens(context, found[0].id, found[1], code):
            raise Refused("recovery_wrong")
        account = found[0]
        codes = _set_password(context, session, account, replacement)
        # Every session is over: whoever was typing wrong passwords in one of them is out.
        forget_password_checks(context, session, account.id)
        return _enter(session, account, visitor, now, codes)


def see_recovery_codes(
    context: Context, person: UUID | None, *, password: str, now: datetime
) -> RecoveryCodes:
    """Only for someone who types their password again (D-160)."""
    fingerprint = confirm_password(context, person, password, now=now)
    # Read where the password is confirmed: a change made meanwhile would give the former ones.
    with context.database.write() as session:
        account = confirmed_account(context, session, person, fingerprint)
        return read_codes(context, session, account.id)


def renew_recovery_codes(
    context: Context, person: UUID | None, *, password: str, now: datetime
) -> RecoveryCodes:
    """The former ones, if there are some, do not work any more (D-160)."""
    fingerprint = confirm_password(context, person, password, now=now)
    with context.database.write() as session:
        account = confirmed_account(context, session, person, fingerprint)
        return RecoveryCodes("ready", give_codes(context, session, account.id))


def confirm_password(context: Context, person: UUID | None, typed: str, *, now: datetime) -> str:
    """Someone signed in types their password again, before what matters most. Gives the
    fingerprint that was checked, for `confirmed_account`, in the transaction that writes."""
    with context.database.read() as session:
        me = require_account(session, person)
        holder, fingerprint = me.id, me.password_hash
    if fingerprint is None:
        raise Refused("account_without_password")
    # Kept whatever happens next.
    count_password_check(context, holder, now=now)
    # Outside any transaction: it is slow.
    if not matches(typed, fingerprint):
        raise Refused("current_password_wrong")
    return fingerprint


def confirmed_account(
    context: Context, session: Session, person: UUID | None, fingerprint: str
) -> User:
    """The account whose password was just checked, unless it changed since."""
    account = require_account(session, person)
    if account.password_hash != fingerprint:
        raise Refused("current_password_wrong")
    forget_password_checks(context, session, account.id)
    return account


def free_pseudonym(
    context: Context, session: Session, text: str, *, holder: UUID | None = None
) -> str:
    pseudonym = _well_formed_pseudonym(context, text)
    found = store.find_by_pseudonym(session, pseudonym)
    if found and found.id != holder:
        raise Refused("pseudonym_taken")
    return pseudonym


def read_profile(
    context: Context, person: UUID | None, *, now: datetime
) -> Profile | GuestLimits | None:
    """None for someone who has done nothing yet."""
    if person is None:
        return None
    settings = context.settings
    with context.database.read() as session:
        found = store.find_person(session, person)
        if found is None:
            return None
        if found.kind == ACCOUNT:
            return Profile(
                found.pseudonym,
                found.email,
                found.first_name,
                found.last_name,
                count_unread(session, person),
                is_admin(session, found),
                deletion.erase_at if (deletion := deletion_store.find(session, person)) else None,
                has_password=found.password_hash is not None,
            )
        warned = found.nearly_deleted_at
        return GuestLimits(
            store.count_cards_created(session, person),
            settings.guest_max_cards,
            settings.guest_inactivity_days,
            nearly_deleted=warned is not None and now - warned < REMINDER,
        )


def change_profile(
    context: Context,
    person: UUID | None,
    *,
    pseudonym: str,
    first_name: str,
    last_name: str,
) -> None:
    """Rights, decks and progress belong to the person, not to the name (CA-44)."""
    with context.database.write() as session:
        me = require_account(session, person)
        name = free_pseudonym(context, session, pseudonym, holder=me.id)
        me.first_name = _optional_name("first_name", first_name)
        me.last_name = _optional_name("last_name", last_name)
        me.pseudonym, me.pseudonym_key = name, pseudonym_key(name)


def check_room(context: Context, session: Session, person: UUID, adding: int) -> None:
    """A session without an account holds a limited number of cards (D-45)."""
    found = store.find_person(session, person)
    limit = context.settings.guest_max_cards
    if found is None or found.kind != GUEST:
        return
    if store.count_cards_created(session, person) + adding > limit:
        raise Refused("guest_cards_limit", limit=limit)


def ensure_test_account(context: Context, *, now: datetime) -> UUID:
    with context.database.read() as session:
        found = store.find_by_google_id(session, TEST_PERSON.google_id)
        if found:
            return found.id
    with context.database.write() as session:
        account = store.find_by_google_id(session, TEST_PERSON.google_id) or store.add_account(
            session, "test", TEST_PERSON.email, google_id=TEST_PERSON.google_id, now=now
        )
        return account.id


def delete_inactive_guests(context: Context, now: datetime) -> int:
    before = now - timedelta(days=context.settings.guest_inactivity_days)
    with context.database.write() as session:
        return store.delete_guests(session, before)


def _enter(
    session: Session,
    account: User,
    visitor: UUID | None,
    now: datetime,
    codes: tuple[str, ...] = (),
) -> SignedIn:
    """Always a new session: the one the browser had could be known to someone else."""
    added = 0
    guest = store.find_person(session, visitor) if visitor else None
    if guest and guest.kind == GUEST:
        added = store.give_everything(session, guest.id, account.id)
    return SignedIn(open_session(session, account, now=now), added, codes)


def _set_password(
    context: Context, session: Session, account: User, fingerprint: str
) -> tuple[str, ...]:
    """The only place that replaces a password: every device is signed out with it, and the
    recovery codes are replaced (D-160). Gives the new ones."""
    account.password_hash = fingerprint
    session_store.sign_out_everywhere(session, account.id)
    return give_codes(context, session, account.id)


def _well_formed_password(context: Context, text: str) -> str:
    try:
        return clean_password(text, min_chars=context.settings.password_min_chars)
    except PasswordRefused as refusal:
        raise Refused(refusal.code, limit=refusal.limit) from None


def _well_formed_pseudonym(context: Context, text: str) -> str:
    limit = context.settings.pseudonym_max_chars
    pseudonym = clean_pseudonym(text, max_chars=limit)
    if pseudonym is None:
        raise Refused("pseudonym_invalid", limit=limit)
    return pseudonym


def _refuse_taken_email(session: Session, email: str) -> None:
    """In the transaction that writes: two sign-ups at once cannot both get it (D-159)."""
    if store.is_email_taken(session, email):
        raise Refused("email_taken")


def _optional_name(field: str, text: str) -> str | None:
    if not text.strip():
        return None
    return accepted(clean_line, field, text, PERSON_NAME_MAX_CHARS)
