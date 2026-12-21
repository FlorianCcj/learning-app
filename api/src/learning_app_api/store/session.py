"""A session that does not see what was deleted but can still come back."""

from sqlalchemy import event
from sqlalchemy.orm import ORMExecuteState, Session, with_loader_criteria

from learning_app_api.store.tables import Card


class AppSession(Session):
    """Every query leaves the deleted cards out, so none can forget to. The few that need them
    ask with `execution_options(with_deleted=True)`."""


@event.listens_for(AppSession, "do_orm_execute")
def _leave_out_deleted(state: ORMExecuteState) -> None:
    if state.is_select and not state.execution_options.get("with_deleted"):
        state.statement = state.statement.options(
            with_loader_criteria(Card, Card.deleted_at.is_(None), include_aliases=True)
        )
