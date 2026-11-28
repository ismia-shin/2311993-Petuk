"""Business logic for the admin area."""

from datetime import timedelta
from http import HTTPStatus
from fastapi import HTTPException
from sqlmodel import Session
from app.admin import repository
from app.admin.schemas import (
    AdminReviewRead,
    AdminUserRead,
    BanRequest,
    RoleChange,
    StatsRead,
    UserPage,
)
from app.audit import repository as audit_repository
from app.audit import service as audit_service
from app.audit.client import ClientInfo
from app.audit.models import AuditAction
from app.audit.schemas import AuditLogRead
from app.auth import repository as auth_repository
from app.users import repository as user_repository
from app.users.models import Role, User
from app.utils import utc_now

def _get_user(session: Session, user_id: int) -> User:
    user = user_repository.get_by_id(session, user_id)
    if user is None:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="User not found")
    return user

def _forbidden(detail: str) -> HTTPException:
    return HTTPException(status_code=HTTPStatus.FORBIDDEN, detail=detail)

def get_stats(session: Session) -> StatsRead:
    week_ago = utc_now() - timedelta(days=7)
    return StatsRead(
        users=repository.count_users(session),
        banned_users=repository.count_users(session, banned=True),
        restaurants=repository.count_restaurants(session),
        reviews=repository.count_reviews(session),
        new_users_7d=repository.count_users(session, since=week_ago),
    )

def list_users(
    session: Session,
    search: str | None,
    role: str | None,
    status: str | None,
    offset: int,
    limit: int,
) -> UserPage:
    users, total = repository.search_users(session, search, role, status, offset, limit)
    return UserPage(
        items=[AdminUserRead.model_validate(user) for user in users],
        total=total,
        offset=offset,
        limit=limit,
    )

def change_role(
    session: Session,
    admin: User,
    user_id: int,
    data: RoleChange,
    client: ClientInfo,
) -> AdminUserRead:
    target = _get_user(session, user_id)
    if target.id == admin.id:
        raise _forbidden("You cannot change your own role")
    old_role = target.role
    target.role = data.role
    saved = user_repository.save(session, target)
    audit_service.record(
        session,
        AuditAction.ROLE_CHANGED,
        client,
        user_id=admin.id,
        email=admin.email,
        detail=f"{saved.email}: {old_role} to {saved.role}",
    )
    return AdminUserRead.model_validate(saved)

def set_ban(
    session: Session,
    admin: User,
    user_id: int,
    data: BanRequest,
    client: ClientInfo,
) -> AdminUserRead:
    target = _get_user(session, user_id)
    if data.banned and target.id == admin.id:
        raise _forbidden("You cannot ban yourself")
    if data.banned and target.role == Role.ADMIN.value:
        raise _forbidden("You cannot ban another admin")

    target.is_banned = data.banned
    target.ban_reason = data.reason if data.banned else None
    saved = user_repository.save(session, target)
    if data.banned:
        auth_repository.revoke_all_for_user(session, saved.id)

    action = AuditAction.USER_BANNED if data.banned else AuditAction.USER_UNBANNED
    detail = f"{saved.email}: {data.reason}" if data.banned else saved.email
    audit_service.record(
        session,
        action,
        client,
        user_id=admin.id,
        email=admin.email,
        detail=detail,
    )
    return AdminUserRead.model_validate(saved)

def list_reviews(session: Session, offset: int, limit: int) -> list[AdminReviewRead]:
    rows = repository.list_reviews(session, offset, limit)
    return [
        AdminReviewRead(
            id=review.id,
            restaurant_id=review.restaurant_id,
            restaurant_name=restaurant_name,
            user_id=review.user_id,
            user_name=user_name,
            overall=round(
                (
                    review.taste
                    + review.atmosphere
                    + review.cleanliness
                    + review.price
                    + review.service
                )
                / 5,
                1,
            ),
            comment=review.comment,
            created_at=review.created_at,
        )
        for review, user_name, restaurant_name in rows
    ]

def list_activity(session: Session, limit: int) -> list[AuditLogRead]:
    entries = audit_repository.list_recent(session, limit)
    return [AuditLogRead.model_validate(entry) for entry in entries]
