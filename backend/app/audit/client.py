"""Who is calling: IP address and browser of the current request."""

from dataclasses import dataclass
from typing import Annotated
from fastapi import Depends, Request

@dataclass(frozen=True)
class ClientInfo:
    ip_address: str | None
    user_agent: str | None

def get_client_info(request: Request) -> ClientInfo:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        ip_address = forwarded.split(",")[0].strip()
    else:
        ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    return ClientInfo(
        ip_address=ip_address[:45] if ip_address else None,
        user_agent=user_agent[:255] if user_agent else None,
    )

Client = Annotated[ClientInfo, Depends(get_client_info)]