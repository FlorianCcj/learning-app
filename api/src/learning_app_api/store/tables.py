"""Every table. Each one arrives with the feature that needs it (TAD, section 3)."""

from datetime import UTC, date, datetime
from typing import Any
from uuid import UUID, uuid7

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    Dialect,
    ForeignKey,
    MetaData,
    TypeDecorator,
    UniqueConstraint,
    false,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# A deck, a card or a label, and only one of them.
_ONE_OBJECT = "(deck_id IS NOT NULL) + (card_id IS NOT NULL) + (label_id IS NOT NULL) = 1"


class UtcDateTime(TypeDecorator[datetime]):
    """SQLite has no time zone: store UTC, give UTC back, refuse a date that does not say."""

    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("a date needs a time zone to be stored")
        return value.astimezone(UTC).replace(tzinfo=None)

    def process_result_value(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        return value.replace(tzinfo=UTC) if value else None


class Table(DeclarativeBase):
    # Alembic can only change a constraint that has a name.
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(table_name)s_%(column_0_N_name)s",
            "uq": "uq_%(table_name)s_%(column_0_N_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_N_name)s_%(referred_table_name)s",
            "pk": "pk_%(table_name)s",
        }
    )
    type_annotation_map = {datetime: UtcDateTime}


class User(Table):
    """A person. Without an account, a `guest`: same decks, same cards, no profile (D-45)."""

    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    kind: Mapped[str]
    created_at: Mapped[datetime]
    # None: the number of the instance, NEW_CARDS_PER_SESSION (D-93).
    new_cards_per_session: Mapped[int | None]

    # What follows is empty for a guest. Google's own identifier: an address can change.
    google_id: Mapped[str | None] = mapped_column(unique=True, index=True)
    email: Mapped[str | None] = mapped_column(index=True)
    pseudonym: Mapped[str | None]
    # The pseudonym without capitals nor accents: two that look the same are the same.
    pseudonym_key: Mapped[str | None] = mapped_column(unique=True, index=True)
    # Empty: this account does not open with a password. Never the password itself (D-164).
    password_hash: Mapped[str | None]
    first_name: Mapped[str | None]
    last_name: Mapped[str | None]
    age_declared_at: Mapped[datetime | None]
    # For a guest: when they came back shortly before everything was deleted (D-77).
    nearly_deleted_at: Mapped[datetime | None]
    # Set when the cards shared one by one are in their reviews (D-53).
    shared_cards_added_at: Mapped[datetime | None]


class LoginSession(Table):
    """A browser that is recognized. Only a fingerprint of what it sends is kept."""

    __tablename__ = "sessions"

    token_hash: Mapped[str] = mapped_column(primary_key=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    created_at: Mapped[datetime]
    last_seen_at: Mapped[datetime]


class RecoveryCodes(Table):
    """All the recovery codes of an account, encrypted together: one of them that is used replaces
    them all (D-160, D-165)."""

    __tablename__ = "recovery_codes"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    sealed: Mapped[str]


class Administrator(Table):
    """Who deals with the reports of the instance. The role goes with the account (D-161, D-166)."""

    __tablename__ = "administrators"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )


class UsedInstallCode(Table):
    """An install code works once, even once the account that used it is gone: never deleted, and
    says nothing about who used it (D-166)."""

    __tablename__ = "used_install_codes"

    fingerprint: Mapped[str] = mapped_column(primary_key=True)
    used_at: Mapped[datetime]


class Deck(Table):
    __tablename__ = "decks"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    # No cascade: the decks of a person who leaves are handed over first (D-38).
    creator_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    name: Mapped[str]
    # The name of the deck it was copied from, as a mention only (D-55).
    copied_from: Mapped[str | None]
    created_at: Mapped[datetime]
    # Deleted, and read only until then (D-56).
    erase_at: Mapped[datetime | None] = mapped_column(index=True)
    # How many cards their creator keeps here from a deck that someone else deleted. Only in
    # their trash.
    kept: Mapped[int | None]
    # Those who handed over the role of creator. Still written, but no rule reads it any more
    # (D-162): the version before hides its reports with it, if we go back to it (D-145).
    former_creator_ids: Mapped[list[str]] = mapped_column(JSON, default=list, server_default="[]")


class Card(Table):
    __tablename__ = "cards"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    deck_id: Mapped[UUID] = mapped_column(ForeignKey("decks.id", ondelete="CASCADE"), index=True)
    creator_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    # The default is for cards written by the previous version during a deployment.
    kind: Mapped[str] = mapped_column(server_default="one_way")
    front: Mapped[str]
    back: Mapped[str]
    created_at: Mapped[datetime]
    # Ratings given before are about another card: they do not count any more.
    meaning_changed_at: Mapped[datetime | None]
    # The name of the deck it was copied from. Empty: one that the copier could not see.
    copied_from: Mapped[str | None]
    # Goes up with each change: two people cannot overwrite each other without knowing.
    version: Mapped[int] = mapped_column(default=1, server_default="1")
    # Deleted a moment ago, until it can no longer be undone (D-100). No query sees it any more:
    # `store/session.py` leaves it out of all of them.
    deleted_at: Mapped[datetime | None] = mapped_column(index=True)


class CardDeletion(Table):
    """Who deleted a card a moment ago: only they can bring it back."""

    __tablename__ = "card_deletions"

    card_id: Mapped[UUID] = mapped_column(
        ForeignKey("cards.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))


class CardEditor(Table):
    """Someone who changed a card of another person: they get it back if the deck disappears
    (D-56)."""

    __tablename__ = "card_editors"

    card_id: Mapped[UUID] = mapped_column(
        ForeignKey("cards.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True, index=True
    )
    created_at: Mapped[datetime]


class CardProgress(Table):
    """Where a person is with a card to review. No row: the card is new."""

    __tablename__ = "progress"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    card_id: Mapped[UUID] = mapped_column(
        ForeignKey("cards.id", ondelete="CASCADE"), primary_key=True, index=True
    )
    # A card can give several things to review (D-147).
    part: Mapped[str] = mapped_column(primary_key=True)
    stability: Mapped[float]
    difficulty: Mapped[float]
    reviewed_on: Mapped[date]
    due_on: Mapped[date]
    again_at: Mapped[datetime | None]
    # The rating that led here: the only one that can be undone.
    rating_id: Mapped[UUID]


class Rating(Table):
    """The history of ratings, kept REVIEW_LOG_DAYS (D-138)."""

    __tablename__ = "review_log"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    # Chosen by the browser, so that a rating sent twice counts once (D-101). Unique per
    # person: nobody learns which identifiers others have used.
    id: Mapped[UUID] = mapped_column(primary_key=True)
    card_id: Mapped[UUID] = mapped_column(ForeignKey("cards.id", ondelete="CASCADE"), index=True)
    part: Mapped[str]
    grade: Mapped[int]
    rated_at: Mapped[datetime] = mapped_column(index=True)
    # The progress to go back to when the rating is undone. None: the card was new.
    before: Mapped[dict[str, str | float | None] | None] = mapped_column(JSON(none_as_null=True))


class CardSuspension(Table):
    """A card that a person set aside. Their progress stays for when they resume it (D-50)."""

    __tablename__ = "card_suspensions"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    card_id: Mapped[UUID] = mapped_column(
        ForeignKey("cards.id", ondelete="CASCADE"), primary_key=True, index=True
    )
    created_at: Mapped[datetime]


class SharedSuspension(Table):
    """A card set aside for everyone, by someone who manages it (D-59)."""

    __tablename__ = "shared_suspensions"

    card_id: Mapped[UUID] = mapped_column(
        ForeignKey("cards.id", ondelete="CASCADE"), primary_key=True
    )
    suspended_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime]


class ImportDraft(Table):
    """A file once read, waiting for its owner to confirm. The file itself is never kept."""

    __tablename__ = "import_drafts"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    created_at: Mapped[datetime]
    content: Mapped[dict[str, Any]] = mapped_column(JSON)
    # Set once imported. The cards then leave `content`.
    report: Mapped[dict[str, Any] | None] = mapped_column(JSON(none_as_null=True))


class Label(Table):
    """Set on decks and cards (`objects`) or on persons (`people`), never both (D-69). On
    screen: a tag while it is private, a folder once shared, a group for people."""

    __tablename__ = "labels"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    kind: Mapped[str]
    creator_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    name: Mapped[str]
    created_at: Mapped[datetime]


class LabelItem(Table):
    """A deck or a card that carries a label."""

    __tablename__ = "label_items"
    __table_args__ = (
        UniqueConstraint("label_id", "deck_id"),
        UniqueConstraint("label_id", "card_id"),
        CheckConstraint("(deck_id IS NULL) <> (card_id IS NULL)", name="one_object"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    label_id: Mapped[UUID] = mapped_column(ForeignKey("labels.id", ondelete="CASCADE"))
    deck_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("decks.id", ondelete="CASCADE"), index=True
    )
    card_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("cards.id", ondelete="CASCADE"), index=True
    )
    added_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime]


class PublicTag(Table):
    """Seen by everyone once the deck is public. Until then, only prepared. Gives no right."""

    __tablename__ = "public_tags"

    deck_id: Mapped[UUID] = mapped_column(
        ForeignKey("decks.id", ondelete="CASCADE"), primary_key=True
    )
    # The name without capitals nor accents: the same tag is found whatever the spelling.
    key: Mapped[str] = mapped_column(primary_key=True, index=True)
    name: Mapped[str]


class Exam(Table):
    __tablename__ = "exams"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str]
    exam_on: Mapped[date]
    created_at: Mapped[datetime]


class ExamTarget(Table):
    """A deck or a label to know on the day of the exam."""

    __tablename__ = "exam_targets"
    __table_args__ = (
        CheckConstraint("(deck_id IS NULL) <> (label_id IS NULL)", name="one_object"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    exam_id: Mapped[UUID] = mapped_column(ForeignKey("exams.id", ondelete="CASCADE"), index=True)
    deck_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("decks.id", ondelete="CASCADE"), index=True
    )
    label_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("labels.id", ondelete="CASCADE"), index=True
    )


class Grant(Table):
    """A right given to a person, or to the members of a group, on one object (D-39)."""

    __tablename__ = "grants"
    __table_args__ = (
        CheckConstraint("(user_id IS NULL) <> (group_id IS NULL)", name="one_subject"),
        CheckConstraint(_ONE_OBJECT, name="one_object"),
        UniqueConstraint("user_id", "deck_id"),
        UniqueConstraint("user_id", "card_id"),
        UniqueConstraint("user_id", "label_id"),
        UniqueConstraint("group_id", "deck_id"),
        UniqueConstraint("group_id", "card_id"),
        UniqueConstraint("group_id", "label_id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    user_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    group_id: Mapped[UUID | None] = mapped_column(ForeignKey("labels.id", ondelete="CASCADE"))
    deck_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("decks.id", ondelete="CASCADE"), index=True
    )
    card_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("cards.id", ondelete="CASCADE"), index=True
    )
    label_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("labels.id", ondelete="CASCADE"), index=True
    )
    right: Mapped[int]
    granted_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    created_at: Mapped[datetime]


class Invitation(Table):
    """A right given to an address. It waits here until its owner opens the object, whether or
    not they already have an account: nobody can tell the difference (D-62, D-64)."""

    __tablename__ = "invitations"
    __table_args__ = (CheckConstraint(_ONE_OBJECT, name="one_object"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    email: Mapped[str] = mapped_column(index=True)
    deck_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("decks.id", ondelete="CASCADE"), index=True
    )
    card_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("cards.id", ondelete="CASCADE"), index=True
    )
    label_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("labels.id", ondelete="CASCADE"), index=True
    )
    right: Mapped[int]
    invited_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    created_at: Mapped[datetime]
    expires_at: Mapped[datetime] = mapped_column(index=True)


class ReviewSource(Table):
    """A deck of someone else, or a folder, that a person added to their reviews (D-50, D-94).
    Kept when the access is lost: it comes back with it."""

    __tablename__ = "review_sources"
    __table_args__ = (
        CheckConstraint("(deck_id IS NULL) <> (label_id IS NULL)", name="one_object"),
        UniqueConstraint("user_id", "deck_id"),
        UniqueConstraint("user_id", "label_id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    deck_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("decks.id", ondelete="CASCADE"), index=True
    )
    label_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("labels.id", ondelete="CASCADE"), index=True
    )
    created_at: Mapped[datetime]


class ReviewExclusion(Table):
    """A deck taken out of one's reviews, although it is one's own or in a followed folder."""

    __tablename__ = "review_exclusions"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    deck_id: Mapped[UUID] = mapped_column(
        ForeignKey("decks.id", ondelete="CASCADE"), primary_key=True, index=True
    )


class Notification(Table):
    """Something a person was told. Names are written as they were; the object may be gone, so
    nothing here refers to it in the database."""

    __tablename__ = "notifications"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    type: Mapped[str]
    kind: Mapped[str]
    actor_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    params: Mapped[dict[str, Any]] = mapped_column(JSON)
    target_kind: Mapped[str | None]
    target_id: Mapped[UUID | None]
    created_at: Mapped[datetime] = mapped_column(index=True)
    read_at: Mapped[datetime | None]


class NotificationSetting(Table):
    """A type of notification that a person turned off (D-54)."""

    __tablename__ = "notification_settings"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    type: Mapped[str] = mapped_column(primary_key=True)


class CardErrorReport(Table):
    """A mistake that someone found in a card, for those who can correct it (D-106)."""

    __tablename__ = "card_error_reports"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    card_id: Mapped[UUID] = mapped_column(ForeignKey("cards.id", ondelete="CASCADE"), index=True)
    author_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    message: Mapped[str]
    created_at: Mapped[datetime]
    closed_at: Mapped[datetime | None]


class RequestCount(Table):
    """How many requests came from one place in one minute, or how many wrong passwords were typed
    in a row for one account. The key says nothing about who."""

    __tablename__ = "request_counts"

    key: Mapped[str] = mapped_column(primary_key=True)
    count: Mapped[int]
    started_at: Mapped[datetime]


class ReadingLink(Table):
    """Read access without an account, to a deck or a folder: limited and revocable (D-97). Only
    a fingerprint of its secret is kept."""

    __tablename__ = "reading_links"
    __table_args__ = (
        CheckConstraint("(deck_id IS NULL) <> (label_id IS NULL)", name="one_object"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    fingerprint: Mapped[str] = mapped_column(unique=True)
    deck_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("decks.id", ondelete="CASCADE"), index=True
    )
    label_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("labels.id", ondelete="CASCADE"), index=True
    )
    created_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    created_at: Mapped[datetime]
    expires_at: Mapped[datetime] = mapped_column(index=True)
    # None: as many people as want.
    max_uses: Mapped[int | None]


class ReadingLinkUse(Table):
    """Who opened a link. The same person counts once (CA-68)."""

    __tablename__ = "reading_link_uses"

    link_id: Mapped[UUID] = mapped_column(
        ForeignKey("reading_links.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True, index=True
    )
    used_at: Mapped[datetime]


class Membership(Table):
    """A person who accepted to be in a group (D-116). Its creator is not a member: they own it."""

    __tablename__ = "memberships"
    __table_args__ = (UniqueConstraint("group_id", "user_id"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    group_id: Mapped[UUID] = mapped_column(ForeignKey("labels.id", ondelete="CASCADE"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    # Invites and removes members, without any right on what the group was given (D-39).
    moderator: Mapped[bool] = mapped_column(default=False)
    # Their first and last names, to those responsible for this group only (D-96).
    show_name: Mapped[bool] = mapped_column(default=False)
    joined_at: Mapped[datetime]


class GroupInvitation(Table):
    """Waits for the person's answer. Declined or expired, it is "without follow-up" to those
    responsible, who never learn which (D-116)."""

    __tablename__ = "group_invitations"
    __table_args__ = (CheckConstraint("(user_id IS NULL) <> (email IS NULL)", name="one_person"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    group_id: Mapped[UUID] = mapped_column(ForeignKey("labels.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    email: Mapped[str | None] = mapped_column(index=True)
    invited_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    created_at: Mapped[datetime]
    expires_at: Mapped[datetime] = mapped_column(index=True)
    declined_at: Mapped[datetime | None]


class GroupLink(Table):
    """A link with a short code to show in class (D-95). Limited in uses, in time or both, and
    revocable. With approval, those responsible let each person in (D-112)."""

    __tablename__ = "group_links"
    __table_args__ = (
        CheckConstraint("expires_at IS NOT NULL OR max_uses IS NOT NULL", name="limited"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    group_id: Mapped[UUID] = mapped_column(ForeignKey("labels.id", ondelete="CASCADE"), index=True)
    # Eight characters that cannot be mistaken for one another, to type in class.
    code: Mapped[str] = mapped_column(unique=True)
    created_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    created_at: Mapped[datetime]
    expires_at: Mapped[datetime | None] = mapped_column(index=True)
    max_uses: Mapped[int | None]
    needs_approval: Mapped[bool] = mapped_column(default=True)


class GroupLinkUse(Table):
    """A person who used a link. A waiting request takes a place; a declined one gives it back
    (D-121)."""

    __tablename__ = "group_link_uses"
    __table_args__ = (UniqueConstraint("link_id", "user_id"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    link_id: Mapped[UUID] = mapped_column(ForeignKey("group_links.id", ondelete="CASCADE"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    # Chosen when asking to enter, kept once accepted (D-96).
    show_name: Mapped[bool]
    used_at: Mapped[datetime]
    # Until someone responsible lets them in.
    waiting: Mapped[bool]


class GroupTeacher(Table):
    """An owner who declared teaching this group: they alone see its tracking (D-108). The app
    does not check the declaration."""

    __tablename__ = "group_teachers"

    group_id: Mapped[UUID] = mapped_column(
        ForeignKey("labels.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True, index=True
    )
    declared_at: Mapped[datetime]


class ProgressStop(Table):
    """A member who stopped sharing their progress with this group's teachers (D-115)."""

    __tablename__ = "progress_stops"

    group_id: Mapped[UUID] = mapped_column(
        ForeignKey("labels.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True, index=True
    )
    stopped_at: Mapped[datetime]


class DeckPublication(Table):
    """A public deck: read by every account, in the catalog (D-46, D-71)."""

    __tablename__ = "deck_publications"

    deck_id: Mapped[UUID] = mapped_column(
        ForeignKey("decks.id", ondelete="CASCADE"), primary_key=True
    )
    published_at: Mapped[datetime]
    published_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    # Optional, with its own filter (D-110).
    language: Mapped[str | None]


class DeckPrivateGrace(Table):
    """A deck made private "later": those who had added it keep reading it until then (D-72)."""

    __tablename__ = "deck_private_graces"

    deck_id: Mapped[UUID] = mapped_column(
        ForeignKey("decks.id", ondelete="CASCADE"), primary_key=True
    )
    until: Mapped[datetime] = mapped_column(index=True)


class Report(Table):
    """A report on a public deck (D-73). Its creator never learns who sent it, nor reads it, unless
    they are an administrator (D-162). Kept REPORT_DAYS after the decision."""

    __tablename__ = "reports"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    # None once the deck is gone: the report stays for whoever sent it.
    deck_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("decks.id", ondelete="SET NULL"), index=True
    )
    deck_name: Mapped[str]
    # Who has the role of creator of the deck. Still written, but no rule reads it any more (D-162):
    # the version before hides the report with it, if we go back to it (D-145). None for a report
    # made before, or once their account is erased.
    deck_creator_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL")
    )
    # Those of the deck, kept here for when it is gone. Same use as above (D-162).
    former_creator_ids: Mapped[list[str]] = mapped_column(JSON, default=list, server_default="[]")
    reporter_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    category: Mapped[str]
    text: Mapped[str]
    # sent, in_progress, done.
    state: Mapped[str] = mapped_column(index=True)
    # removed or kept, once done.
    decision: Mapped[str | None]
    created_at: Mapped[datetime]
    decided_at: Mapped[datetime | None] = mapped_column(index=True)


class ReportComment(Table):
    """Written by whoever sent the report, or by an administrator."""

    __tablename__ = "report_comments"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    report_id: Mapped[UUID] = mapped_column(
        ForeignKey("reports.id", ondelete="CASCADE"), index=True
    )
    by_admin: Mapped[bool]
    text: Mapped[str]
    created_at: Mapped[datetime]


class CatalogRemoval(Table):
    """A deck taken out of the catalog: its creator contests once, and only an administrator lets
    it be published again (D-73)."""

    __tablename__ = "catalog_removals"

    deck_id: Mapped[UUID] = mapped_column(
        ForeignKey("decks.id", ondelete="CASCADE"), primary_key=True
    )
    reason: Mapped[str]
    removed_at: Mapped[datetime]
    contest: Mapped[str | None]
    contested_at: Mapped[datetime | None]
    republish_allowed: Mapped[bool] = mapped_column(default=False)


class Transfer(Table):
    """The role of creator offered to someone, who must accept (D-67). One at a time per object.
    The creator keeps the role until someone accepts. After a refusal or a missed deadline, the
    app suggests the next person in the order of succession (D-38); without an answer from the
    creator, the role is offered to them."""

    __tablename__ = "transfers"
    __table_args__ = (UniqueConstraint("target_kind", "target_id"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    # deck, card or label: no foreign key, as for notifications.
    target_kind: Mapped[str]
    target_id: Mapped[UUID]
    # Asked now; None while the creator is to answer about `suggested_id`.
    candidate_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    answer_by: Mapped[datetime | None] = mapped_column(index=True)
    suggested_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    suggested_at: Mapped[datetime | None] = mapped_column(index=True)
    # Those who declined or did not answer: never asked again in this transfer.
    tried: Mapped[list[str]] = mapped_column(JSON, default=list)
    started_at: Mapped[datetime]
    # After an account deletion: nobody is left to answer, the next person is asked at once.
    succession: Mapped[bool] = mapped_column(default=False, server_default=false())


class AccountDeletion(Table):
    """An account that its owner deleted: signed out everywhere, and only able to cancel until
    `erase_at` (D-80). `designated`: "deck:<id>" or "label:<id>" -> the heir they chose."""

    __tablename__ = "account_deletions"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    asked_at: Mapped[datetime]
    erase_at: Mapped[datetime] = mapped_column(index=True)
    designated: Mapped[dict[str, str]] = mapped_column(JSON, default=dict)
