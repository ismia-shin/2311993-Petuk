"""Reusable permission dependency for the admin routes."""

from typing import Annotated
from fastapi import Depends
from app.rbac import Permission, require_permission
from app.users.models import User

CanManageUsers = Annotated[
    User, Depends(require_permission(Permission.MANAGE_USERS))
]