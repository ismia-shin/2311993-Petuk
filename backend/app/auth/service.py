"""Business logic for authentication."""

from datetime import timedelta
from http import HTTPStatus
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session
from app.audit import service as audit_service
from app.audit.client import ClientInfo
from app.audit.models import AuditAction
from app.auth import repository as auth_repository
from app.auth.models import RefreshToken
from app.auth.schemas import LoginRequest, SignupRequest
from app.auth.security import (
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_token,
    verify_password,
)
from app.config import settings
from app.users import repository as user_repository
from app.users.models import User
from app.utils import as_utc, utc_now
from datetime import datetime, timedelta
from typing import NoReturn

def signup(session: Session, data: SignupRequest) -> User:
    email = data.email.lower()
    if user_repository.get_by_email(session, email) is not None:
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT, detail="Email already registered"
        )
    user = User(
        email=email,
        name=data.name,
        password_hash=hash_password(data.password),
        role=data.role,
    )
    try:
        return user_repository.save(session, user)
    except IntegrityError:
        # Two signups with the same email at the same moment
        session.rollback()
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT, detail="Email already registered"
        ) from None

def _issue_tokens(session: Session, user: User) -> tuple[str, str]:
    """Create an access token and a new stored refresh token."""
    raw_token, token_hash = generate_refresh_token()
    expires_at = utc_now() + timedelta(days=settings.refresh_token_days)
    auth_repository.save(
        session,
        RefreshToken(user_id=user.id, token_hash=token_hash, expires_at=expires_at),
    )
    return create_access_token(user.id, user.role), raw_token

def _lockout_error(locked_until: datetime) -> HTTPException:
    seconds = max(1, int((as_utc(locked_until) - utc_now()).total_seconds()))
    minutes = (seconds + 59) // 60
    return HTTPException(
        status_code=HTTPStatus.TOO_MANY_REQUESTS,
        detail=f"Too many failed login attempts. Try again in {minutes} minute(s).",
        headers={"Retry-After": str(seconds)},
    )

def _register_failed_login(
    session: Session, user: User, email: str, client: ClientInfo
) -> NoReturn:
    """Count a wrong password. Lock the account on the 5th one in a row."""
    attempts = user.failed_login_count + 1
    if attempts >= settings.max_failed_logins:
        user.failed_login_count = 0
        user.locked_until = utc_now() + timedelta(minutes=settings.lockout_minutes)
        user_repository.save(session, user)
        audit_service.record(
            session,
            AuditAction.LOGIN_FAILED,
            client,
            user_id=user.id,
            email=email,
            detail=f"Account locked for {settings.lockout_minutes} minutes",
        )
        raise _lockout_error(user.locked_until)

    user.failed_login_count = attempts
    user_repository.save(session, user)
    audit_service.record(
        session,
        AuditAction.LOGIN_FAILED,
        client,
        user_id=user.id,
        email=email,
        detail=f"Wrong password (attempt {attempts} of {settings.max_failed_logins})",
    )
    raise HTTPException(
        status_code=HTTPStatus.UNAUTHORIZED, detail="Invalid email or password"
    )

def login(
    session: Session, data: LoginRequest, client: ClientInfo
) -> tuple[str, str]:
    """Return (access token, raw refresh token)."""
    email = data.email.lower()
    user = user_repository.get_by_email(session, email)

    if (
        user is not None
        and user.locked_until is not None
        and as_utc(user.locked_until) > utc_now()
    ):
        audit_service.record(
            session,
            AuditAction.LOGIN_FAILED,
            client,
            user_id=user.id,
            email=email,
            detail="Account is locked",
        )
        raise _lockout_error(user.locked_until)

    if user is None:
        audit_service.record(
            session,
            AuditAction.LOGIN_FAILED,
            client,
            email=email,
            detail="Unknown email",
        )
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED, detail="Invalid email or password"
        )
    if not verify_password(data.password, user.password_hash):
        _register_failed_login(session, user, email, client)

    if user.is_banned:
        audit_service.record(
            session,
            AuditAction.LOGIN_FAILED,
            client,
            user_id=user.id,
            email=email,
            detail="Account is banned",
        )
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail="Account is banned"
        )

    if user.failed_login_count or user.locked_until is not None:
        user.failed_login_count = 0
        user.locked_until = None
        user_repository.save(session, user)

    tokens = _issue_tokens(session, user)
    audit_service.record(
        session, AuditAction.LOGIN, client, user_id=user.id, email=email
    )
    return tokens

def refresh(session: Session, raw_token: str | None) -> tuple[str, str]:
    """Swap a valid refresh token for a new pair (rotation)."""
    invalid = HTTPException(
        status_code=HTTPStatus.UNAUTHORIZED, detail="Invalid refresh token"
    )
    if not raw_token:
        raise invalid
    stored = auth_repository.get_by_hash(session, hash_token(raw_token))
    if (
        stored is None
        or stored.revoked_at is not None
        or as_utc(stored.expires_at) <= utc_now()
    ):
        raise invalid
    user = user_repository.get_by_id(session, stored.user_id)
    if user is None or user.is_banned:
        raise invalid
    # Rotation: the old token can never be used again
    auth_repository.revoke(session, stored)
    return _issue_tokens(session, user)

def logout(session: Session, raw_token: str | None, client: ClientInfo) -> None:
    if not raw_token:
        return
    stored = auth_repository.get_by_hash(session, hash_token(raw_token))
    if stored is not None and stored.revoked_at is None:
        auth_repository.revoke(session, stored)
        audit_service.record(
            session, AuditAction.LOGOUT, client, user_id=stored.user_id
        )

def logout_all(session: Session, user: User, client: ClientInfo) -> None:
    auth_repository.revoke_all_for_user(session, user.id)
    audit_service.record(
        session,
        AuditAction.LOGOUT,
        client,
        user_id=user.id,
        email=user.email,
        detail="All devices",
    )