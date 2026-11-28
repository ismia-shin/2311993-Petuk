"""Database access for the admin area."""

from datetime import datetime
from sqlalchemy import or_
from sqlmodel import Session, col, func, select
from app.restaurants.models import Restaurant
from app.reviews.models import Review
from app.users.models import User

def _count(session: Session, model, *conditions) -> int:
    statement = select(func.count()).select_from(model)
    for condition in conditions:
        statement = statement.where(condition)
    return session.exec(statement).one()

def count_users(
    session: Session, banned: bool | None = None, since: datetime | None = None
) -> int:
    conditions = []
    if banned is not None:
        conditions.append(col(User.is_banned).is_(banned))
    if since is not None:
        conditions.append(col(User.created_at) >= since)
    return _count(session, User, *conditions)

def count_restaurants(session: Session) -> int:
    return _count(session, Restaurant)

def count_reviews(session: Session) -> int:
    return _count(session, Review)

def search_users(
    session: Session,
    search: str | None,
    role: str | None,
    status: str | None,
    offset: int,
    limit: int,
) -> tuple[list[User], int]:
    """One page of users that match the filters, and how many match in total."""
    statement = select(User)
    if search:
        pattern = f"%{search.lower()}%"
        statement = statement.where(
            or_(
                func.lower(col(User.email)).like(pattern),
                func.lower(col(User.name)).like(pattern),
            )
        )
    if role:
        statement = statement.where(User.role == role)
    if status == "banned":
        statement = statement.where(col(User.is_banned).is_(True))
    elif status == "active":
        statement = statement.where(col(User.is_banned).is_(False))

    total = session.exec(
        select(func.count()).select_from(statement.subquery())
    ).one()
    page = statement.order_by(col(User.id).desc()).offset(offset).limit(limit)
    return list(session.exec(page).all()), total

def list_reviews(
    session: Session, offset: int, limit: int
) -> list[tuple[Review, str, str]]:
    """Latest reviews with the reviewer's and the restaurant's name."""
    statement = (
        select(Review, User.name, Restaurant.name)
        .join(User, col(User.id) == Review.user_id)
        .join(Restaurant, col(Restaurant.id) == Review.restaurant_id)
        .order_by(col(Review.created_at).desc(), col(Review.id).desc())
        .offset(offset)
        .limit(limit)
    )
    return [
        (review, user_name, restaurant_name)
        for review, user_name, restaurant_name in session.exec(statement).all()
    ]