"""
app/schemas/token.py
====================
MVC ROLE: **MODEL** (backend). Pydantic data structures that define the shape
of the JWT token responses and the refresh request body. Pure data definitions,
no request-handling logic.

Pydantic shapes for the JWT responses and the refresh request.
"""

from pydantic import BaseModel


class Token(BaseModel):
    """Returned by /auth/login — both tokens."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class AccessToken(BaseModel):
    """Returned by /auth/refresh — a fresh access token only."""
    access_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    """Body for /auth/refresh."""
    refresh_token: str
