"""Response schema for the activity log."""

from datetime import datetime
from pydantic import BaseModel, ConfigDict

class AuditLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int | None
    email: str | None
    action: str
    detail: str | None
    ip_address: str | None
    user_agent: str | None
    created_at: datetime