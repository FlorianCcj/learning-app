"""Settings read from environment variables, checked before anything starts.

The app stops here rather than run with a setting that opens a hole, such as a fake login
in production (D-85), or with two settings that contradict each other (TAD, section 9).
"""

from typing import Literal, Self
from urllib.parse import urlsplit

from pydantic import Field, HttpUrl, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

SECRET_MIN_CHARS = 32
# Where development may run: this machine only (#34).
LOCAL_HOSTS = {"localhost", "127.0.0.1", "[::1]", "::1"}
LOCAL_SUFFIXES = (".localhost", ".test")
# This machine, seen from a container.
DOCKER_HOST = "host.docker.internal"
# The greatest size of a name that a request gives (routes/texts.py): a setting that limits a name
# stops there too, or the routes would refuse what it allows.
NAME_MAX_CHARS = 200
# The same for the install code: one that the route refuses could never be used.
INSTALL_CODE_MAX_CHARS = 200
# docker-compose.yml gives secrets that start with this: they are public, like the repository.
LOCAL_SECRET_PREFIX = "local-only"  # noqa: S105 - a marker, not a secret


class DatabaseSettings(BaseSettings):
    """Enough to change an online database by hand, from this machine (docs/deployment.md)."""

    # hide_input_in_errors: a refused start must not print the secrets in the logs.
    # env_ignore_empty: docker compose passes "" when nothing is set.
    model_config = SettingsConfigDict(
        frozen=True, env_ignore_empty=True, hide_input_in_errors=True, extra="ignore"
    )

    database_url: str = Field(pattern=r"^(sqlite:///|libsql://|https?://)")
    database_auth_token: SecretStr | None = None


class Settings(DatabaseSettings):
    # Strict unless told otherwise: forgetting the variable must not weaken a real instance.
    app_env: Literal["production", "development"] = "production"
    auth_mode: Literal["password", "google", "mock", "off"] = "password"
    public_url: HttpUrl
    # Set to 1 by Vercel itself, never by hand: the app runs online (#34).
    vercel: bool = False

    session_secret: SecretStr | None = None
    cron_secret: SecretStr | None = None
    google_client_id: str | None = None
    google_client_secret: SecretStr | None = None
    # Whoever types it becomes an administrator, once (D-161). Empty: nobody.
    install_code: SecretStr | None = Field(default=None, max_length=INSTALL_CODE_MAX_CHARS)

    # Where the address of the visitor is, when a proxy stands in front of the API. Only name
    # a header that this proxy always writes itself: a visitor could send any other one.
    client_ip_header: str | None = None
    # Writes per minute: for one browser, and for one address, which a whole school can share.
    rate_limit_session: int = Field(default=300, ge=1)
    rate_limit_address: int = Field(default=3000, ge=1)

    # At most PASSWORD_MAX_CHARS, in domain/accounts.py.
    password_min_chars: int = Field(default=16, ge=8, le=128)
    # Wrong passwords in a row for one pseudonym or address, then the wait, counted from the last
    # one. Counted apart, the same for someone signed in who types their password again. A day at
    # most: older counts are erased.
    sign_in_attempts: int = Field(default=5, ge=1)
    sign_in_wait_minutes: int = Field(default=15, ge=1, le=24 * 60)
    # Sign-ins, sign-ups, changes of password and recovery codes asked for, per minute from one
    # address, which a whole school can share. Each one costs the computation of a fingerprint.
    sign_in_rate_limit_address: int = Field(default=300, ge=1)
    # Recovery codes given at a time: two at least, the screens speak of several. Those already
    # given stay as they are.
    recovery_codes: int = Field(default=8, ge=2, le=20)
    # Recovery codes tried per minute from one address, counted apart from the sign-ins (D-160).
    recovery_rate_limit_address: int = Field(default=60, ge=1)

    anonymous_enabled: bool = True
    guest_inactivity_days: int = Field(default=30, ge=1)
    guest_warning_days: int = Field(default=7, ge=0)
    guest_max_cards: int = Field(default=500, ge=1)
    session_days: int = Field(default=30, ge=1)

    # The age, the text that sets it and its address go together (D-90).
    min_age: int = Field(default=15, ge=1)
    min_age_law: str = (
        "article 45 de la loi n° 78-17 du 6 janvier 1978, dite Informatique et Libertés"
    )
    min_age_law_url: HttpUrl = HttpUrl(
        "https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000037823135"
    )
    pseudonym_max_chars: int = Field(default=30, ge=3, le=NAME_MAX_CHARS)

    deck_trash_days: int = Field(default=30, ge=1)
    notification_days: int = Field(default=180, ge=1)
    card_error_max_chars: int = Field(default=1000, ge=1)
    card_undo_seconds: int = Field(default=10, ge=1)
    invitation_days: int = Field(default=30, ge=1)
    member_list_max: int = Field(default=200, ge=1)
    reading_link_days: int = Field(default=30, ge=1)
    # Proposed when a reading link is made: its author changes them (D-97).
    reading_link_uses: int = Field(default=40, ge=1)
    # Proposed when a link to enter a group is made (D-95).
    invite_link_days: int = Field(default=14, ge=1)
    # Those who added a public deck made private "later" keep it so long (D-72).
    deck_private_grace_days: int = Field(default=30, ge=1)
    # A report is erased so long after its decision (D-73).
    report_days: int = Field(default=365, ge=1)
    # To accept the role of creator; then for the creator to answer about the next person (D-67).
    transfer_accept_days: int = Field(default=30, ge=1)
    transfer_creator_reply_days: int = Field(default=7, ge=1)
    invite_link_uses: int = Field(default=40, ge=1)

    deck_name_max_chars: int = Field(default=100, ge=1, le=NAME_MAX_CHARS)
    card_field_max_chars: int = Field(default=10_000, ge=1)

    exam_final_days: int = Field(default=3, ge=1)
    exam_max_days: int = Field(default=730, ge=1)

    label_name_max_chars: int = Field(default=50, ge=1, le=NAME_MAX_CHARS)
    public_tags_max: int = Field(default=5, ge=0)
    public_tag_max_chars: int = Field(default=30, ge=1, le=NAME_MAX_CHARS)

    day_start_hour_utc: int = Field(default=2, ge=0, le=23)
    again_minutes: int = Field(default=10, ge=1, lt=24 * 60)
    # The bounds advised by FSRS: beyond, cards come back every day or almost never.
    fsrs_retention: float = Field(default=0.9, ge=0.7, le=0.97)
    fragile_below: float = Field(default=0.7, gt=0, lt=1)
    new_cards_per_session: int = Field(default=20, ge=1, le=1000)
    # The site's proxy cuts what it forwards at 10 MB, and Vercel at 4.5 MB (D-142).
    import_max_mb: int = Field(default=4, ge=1, le=10)
    import_max_cards: int = Field(default=10_000, ge=1)
    # An Anki collection once unpacked: a bigger one is refused (D-91).
    import_max_unpacked_mb: int = Field(default=200, ge=1)
    # Seconds to read an Anki collection: past them, it is refused (#26).
    import_max_seconds: int = Field(default=10, ge=1)
    import_draft_hours: int = Field(default=24, ge=1)
    account_deletion_days: int = Field(default=30, ge=0)
    backup_days: int = Field(default=1, ge=0)
    review_log_days: int = Field(default=365, ge=1)
    offline_rating_max_days: int = Field(default=30, ge=0)

    # Set at build time from git (D-122).
    app_version: str = "dev"
    app_commit: str | None = None

    @property
    def password_sign_in(self) -> bool:
        """The fake Google offers both, to try them on the same stack."""
        return self.auth_mode in ("password", "mock")

    @property
    def share_by_address(self) -> bool:
        """Only where Google, or the fake one, proves the addresses (D-163). It names the modes that
        do: one added later starts closed."""
        return self.auth_mode in ("google", "mock")

    @field_validator("install_code", mode="before")
    @classmethod
    def trim_install_code(cls, given: object) -> object:
        """A line break pasted with it does not count. Nothing left: no code, rather than one that
        an empty field would match."""
        return (given.strip() or None) if isinstance(given, str) else given

    @model_validator(mode="after")
    def refuse_unsafe_settings(self) -> Self:
        problems = [*self._contradictions()]
        if self.app_env == "production":
            problems += self._holes_in_production()
        elif (
            self.vercel
            or not _is_local(self.public_url.host or "")
            or not _is_local_database(self.database_url)
        ):
            # Development lifts every check below, the fake Google login included (#34, #55).
            problems.append(
                "APP_ENV must be production once online: on Vercel, or with a PUBLIC_URL"
                " or a DATABASE_URL that is not on this machine"
            )
        if problems:
            raise ValueError("; ".join(problems))
        return self

    def _contradictions(self) -> list[str]:
        problems = []
        if self.auth_mode == "google" and not (self.google_client_id and self.google_client_secret):
            problems.append("AUTH_MODE=google needs GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET")
        if self.account_deletion_days < self.backup_days:
            problems.append("ACCOUNT_DELETION_DAYS must be at least BACKUP_DAYS")
        if self.review_log_days < self.offline_rating_max_days:
            problems.append("REVIEW_LOG_DAYS must be at least OFFLINE_RATING_MAX_DAYS")
        return problems

    def _holes_in_production(self) -> list[str]:
        problems = []
        if self.auth_mode != "password":
            # Google comes back beside the password in another story (D-159).
            problems.append("AUTH_MODE must be password in production")
        if self.public_url.scheme != "https":
            problems.append("PUBLIC_URL must use https in production")
        if self.database_url.startswith("http://"):
            problems.append("DATABASE_URL must be encrypted in production")
        if not self.client_ip_header:
            # Behind a host, the address of the connection is the host's: one count for all (#32).
            problems.append("CLIENT_IP_HEADER must name the header of the visitor's address")
        for name in ("session_secret", "cron_secret"):
            if _is_weak(getattr(self, name)):
                problems.append(
                    f"{name.upper()} must be a private value of at least {SECRET_MIN_CHARS}"
                    " characters in production"
                )
        if self.session_secret and self.session_secret == self.cron_secret:
            problems.append("CRON_SECRET must differ from SESSION_SECRET")
        # Without one, nobody can become an administrator: nothing to refuse.
        if self.install_code:
            if _is_weak(self.install_code):
                problems.append(
                    f"INSTALL_CODE must be a private value of at least {SECRET_MIN_CHARS}"
                    " characters in production"
                )
            if self.install_code in (self.session_secret, self.cron_secret):
                # Typed in a page: whoever learns it would have the other one too.
                problems.append("INSTALL_CODE must differ from SESSION_SECRET and CRON_SECRET")
        return problems


def _is_local(host: str) -> bool:
    return host in LOCAL_HOSTS or host.endswith(LOCAL_SUFFIXES)


def _is_local_database(url: str) -> bool:
    """A file, or a test server: on this machine, or in the same Docker network, where a name has
    no dot. Turso's own addresses are always encrypted."""
    if url.startswith("sqlite:"):
        return True
    parts = urlsplit(url)
    host = parts.hostname or ""
    in_docker = host == DOCKER_HOST or not {".", ":"} & set(host)
    return parts.scheme == "http" and (_is_local(host) or in_docker)


def _is_weak(secret: SecretStr | None) -> bool:
    value = secret.get_secret_value() if secret else ""
    return len(value) < SECRET_MIN_CHARS or value.startswith(LOCAL_SECRET_PREFIX)
