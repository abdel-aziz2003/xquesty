"""
app/routers/auth.py
==================
MVC ROLE: **CONTROLLER** (backend). A FastAPI router receives HTTP requests,
validates input via schemas, delegates business logic to the service layer,
and shapes the HTTP response. It coordinates Model and View — it owns no data
of its own and renders no UI.

The authentication endpoints, mounted under /auth:

  POST /auth/register  — create an account
  POST /auth/login     — exchange credentials for access+refresh tokens
  POST /auth/refresh   — exchange a refresh token for a new access token
  POST /auth/logout    — (stateless) confirm logout; client clears its tokens
  GET  /auth/me        — return the current authenticated user
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.security import create_access_token, create_refresh_token, decode_token
from app.models.user import User
from app.schemas.token import AccessToken, RefreshRequest, Token
from app.schemas.user import UserCreate, UserOut
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate, db: Session = Depends(get_db)):
    """Register a new candidate or recruiter."""
    return auth_service.register_user(db, data)


@router.post("/login", response_model=Token)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """Log in with email (as `username`) + password; returns both tokens."""
    user = auth_service.authenticate_user(db, form.username, form.password)
    return Token(
        access_token=create_access_token(user.id, user.role),
        refresh_token=create_refresh_token(user.id, user.role),
    )


@router.post("/refresh", response_model=AccessToken)
def refresh(body: RefreshRequest, db: Session = Depends(get_db)):
    """Issue a new access token from a valid refresh token."""
    invalid = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid refresh token",
    )
    try:
        payload = decode_token(body.refresh_token)
    except JWTError:
        raise invalid
    if payload.get("type") != "refresh":
        raise invalid
    user = db.query(User).filter(User.id == int(payload.get("sub", 0))).first()
    if user is None or not user.is_active:
        raise invalid
    return AccessToken(access_token=create_access_token(user.id, user.role))


@router.post("/logout")
def logout(current_user: User = Depends(get_current_user)):
    """
    Stateless logout: there is no server session to destroy, so the client
    simply discards its tokens. This endpoint confirms an authenticated
    session and exists for API symmetry. (True server-side revocation would
    require a token denylist — noted for a future hardening sprint.)
    """
    return {"message": "Logged out. Please discard your tokens."}


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    """Return the currently authenticated user."""
    return current_user
