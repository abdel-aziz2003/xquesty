"""
app/core/deps.py
================
MVC ROLE: **CONTROLLER** (backend, request-handling dependencies). These are
the FastAPI dependencies that gate requests — extracting the bearer token,
resolving the current user, and enforcing roles. They are part of the request/
response coordination layer, injected into Controllers (routers).

Reusable FastAPI dependencies for authentication & authorization.

  * oauth2_scheme     — extracts the Bearer token from the Authorization header
                        (and powers Swagger's "Authorize" button).
  * get_current_user  — decodes the access token and loads the User, or 401s.
  * require_role(...)  — guard that 403s unless the user has an allowed role
                        (used by later sprints; defined now for completeness).
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_token
from app.models.user import User

# tokenUrl points Swagger at our login endpoint so "Authorize" works.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Resolve the current user from a valid ACCESS token, or raise 401."""
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_token(token)
        if payload.get("type") != "access":   # refresh tokens cannot access APIs
            raise credentials_error
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_error
    except JWTError:
        raise credentials_error

    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None or not user.is_active:
        raise credentials_error
    return user


def require_role(*allowed_roles: str):
    """Dependency factory: allow only users whose role is in allowed_roles."""
    def checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return current_user
    return checker
