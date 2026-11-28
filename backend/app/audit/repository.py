"""Database access for the activity log."""

from sqlmodel import Session, col, select
from app.audit.models import AuditLog

def add(session: Session, entry: AuditLog) -> None:
    session.add(entry)
    session.commit()

def list_recent(session: Session, limit: int) -> list[AuditLog]:
    statement = (
        select(AuditLog)
        .order_by(col(AuditLog.created_at).desc(), col(AuditLog.id).desc())
        .limit(limit)
    )
    return list(session.exec(statement).all())