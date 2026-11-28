"""REST endpoints for the admin area."""

from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session
from app.admin import service
from app.admin.dependencies import CanManageUsers
from app.admin.schemas import (
    AdminReviewRead,
    AdminUserRead,
    BanRequest,
    RoleChange,
    StatsRead,
    UserPage,
)
from app.audit.client import Client
from app.audit.schemas import AuditLogRead
from app.database import get_session

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/stats", response_model=StatsRead)
def get_stats(_admin: CanManageUsers, session: Session = Depends(get_session)):
    """Counts for the overview tab."""
    return service.get_stats(session)

@router.get("/users", response_model=UserPage)
def list_users(
    _admin: CanManageUsers,
    search: str | None = Query(default=None, max_length=100),
    role: Literal["customer", "owner", "admin"] | None = Query(default=None),
    status: Literal["active", "banned"] | None = Query(default=None),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=50),
    session: Session = Depends(get_session),
):
    """Users with search, role and status filters, and pagination."""
    return service.list_users(session, search, role, status, offset, limit)

@router.put("/users/{user_id}/role", response_model=AdminUserRead)
def change_role(
    user_id: int,
    data: RoleChange,
    admin: CanManageUsers,
    client: Client,
    session: Session = Depends(get_session),
):
    """Change a user's role (never your own)."""
    return service.change_role(session, admin, user_id, data, client)

@router.put("/users/{user_id}/ban", response_model=AdminUserRead)
def set_ban(
    user_id: int,
    data: BanRequest,
    admin: CanManageUsers,
    client: Client,
    session: Session = Depends(get_session),
):
    """Ban (with a reason) or unban a user."""
    return service.set_ban(session, admin, user_id, data, client)

@router.get("/reviews", response_model=list[AdminReviewRead])
def list_reviews(
    _admin: CanManageUsers,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    session: Session = Depends(get_session),
):
    """Latest reviews of all restaurants, for moderation."""
    return service.list_reviews(session, offset, limit)

@router.get("/activity", response_model=list[AuditLogRead])
def list_activity(
    _admin: CanManageUsers,
    limit: int = Query(default=50, ge=1, le=100),
    session: Session = Depends(get_session),
):
    """The most recent events, newest first."""
    return service.list_activity(session, limit)