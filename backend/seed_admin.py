"""
backend/seed_admin.py
=====================
Seed (or reset) the platform admin account. Admins cannot self-register
(security), so they are created here manually.

Usage (from project root, backend venv):
    backend\\.venv\\Scripts\\python.exe backend\\seed_admin.py
    backend\\.venv\\Scripts\\python.exe backend\\seed_admin.py admin@xquesty.com "MyPass123"

Idempotent: creates the admin if missing, otherwise ensures role=admin, active,
and (re)sets the password to the provided/default value.
"""

import sys

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User, UserRole

# NOTE: use a real, non-reserved TLD. Pydantic EmailStr rejects ".local"
# (special-use/reserved), which would 500 /auth/me on serialization.
DEFAULT_EMAIL = "admin@xquesty.com"
DEFAULT_PASSWORD = "Admin!2345"


def main():
    email = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_EMAIL
    password = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_PASSWORD
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        if user is None:
            user = User(
                email=email,
                password_hash=hash_password(password),
                role=UserRole.ADMIN.value,
                is_active=True,
            )
            db.add(user)
            action = "created"
        else:
            user.role = UserRole.ADMIN.value
            user.is_active = True
            user.password_hash = hash_password(password)
            action = "updated"
        db.commit()
        db.refresh(user)
        print(f"Admin {action}: {email} (id={user.id})")
    finally:
        db.close()


if __name__ == "__main__":
    main()
