# app/auth.py
from collections.abc import Mapping
from typing import Any

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer_scheme = HTTPBearer(auto_error=False)

# Demo token store. A support agent may read every ticket; a customer may
# only read tickets that belong to them.
TOKENS = {
    "valid-token": {"user_id": 0, "name": "Support Agent", "role": "agent"},
    "userA": {"user_id": 1, "name": "Alice Anderson", "role": "customer"},
    "userB": {"user_id": 2, "name": "Bob Brown", "role": "customer"},
}

UNAUTHORIZED_HEADERS = {"WWW-Authenticate": "Bearer"}

def require_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict:
    """Resolve the caller from the Authorization header, or raise 401."""

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Missing or invalid Authorization header",
            headers=UNAUTHORIZED_HEADERS,
        )

    token = credentials.credentials

    user = TOKENS.get(token)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers=UNAUTHORIZED_HEADERS,
        )

    return user


def can_read_ticket(user: dict, ticket: Mapping[str, Any]) -> bool:
    """An agent reads anything; a customer only reads their own tickets."""

    if user["role"] == "agent":
        return True

    return int(ticket["customer_id"]) == user["user_id"]
