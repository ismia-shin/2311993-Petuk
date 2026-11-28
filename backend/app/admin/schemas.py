"""Request and response schemas for the admin area."""

from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

class AdminUserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    name: str
    role: str
    is_banned: bool
    ban_reason: str | None
    created_at: datetime

class UserPage(BaseModel):
    """One page of users plus the total, so the browser can show page numbers."""

    items: list[AdminUserRead]
    total: int
    offset: int
    limit: int

class RoleChange(BaseModel):
    role: Literal["customer", "owner", "admin"]

class BanRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    banned: bool
    reason: str | None = Field(default=None, max_length=255)

    @model_validator(mode="after")
    def reason_required_to_ban(self) -> "BanRequest":
        if self.banned and not self.reason:
            raise ValueError("A reason is required to ban a user")
        return self

class StatsRead(BaseModel):
    users: int
    banned_users: int
    restaurants: int
    reviews: int
    new_users_7d: int

class AdminReviewRead(BaseModel):
    id: int
    restaurant_id: int
    restaurant_name: str
    user_id: int
    user_name: str
    overall: float
    comment: str | None
    created_at: datetime