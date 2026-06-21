"""
app/services/auth_service.py
============================
MVC ROLE: **CONTROLLER** (backend, business-logic layer). Services hold the
application logic the router delegates to (validate duplicates, hash, persist,
authenticate). They sit between the Controller's HTTP layer (routers) and the
Model (ORM), keeping routers thin.

Business logic for authentication. Routers stay thin by delegating here.

  * get_user_by_email — lookup helper
  * register_user     — reject duplicate email, hash password, insert
  * authenticate_user — verify credentials for login
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.user import User
from app.schemas.user import UserCreate


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email).first()


def register_user(db: Session, data: UserCreate) -> User:
    """Create a new user. 409 if the email is already taken."""
    if get_user_by_email(db, data.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )
    user = User(
        email=data.email,
        password_hash=hash_password(data.password),
        role=data.role.value,
    )
    db.add(user)
    db.commit()
    db.refresh(user)   # reload to get DB-generated id/timestamps
    return user


def authenticate_user(db: Session, email: str, password: str) -> User:
    """Return the user if email+password are valid, else raise 401/403."""
    user = get_user_by_email(db, email)
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled",
        )
    return user
