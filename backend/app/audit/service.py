"""Business logic for the activity log."""

from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import Session
from app.audit import repository
from app.audit.client import ClientInfo
from app.audit.models import AuditAction, AuditLog

def record(
    session: Session,
    action: AuditAction,
    client: ClientInfo,
    *,
    user_id: int | None = None,
    email: str | None = None,
    detail: str | None = None,
) -> None:
    """Write one log row. A logging problem must never break the real request."""
    entry = AuditLog(
        user_id=user_id,
        email=email[:255] if email else None,
        action=action.value,
        detail=detail[:255] if detail else None,
        ip_address=client.ip_address,
        user_agent=client.user_agent,
    )
    try:
        repository.add(session, entry)
    except SQLAlchemyError:
        session.rollback()