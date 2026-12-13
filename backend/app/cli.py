import os

from sqlalchemy import func, select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.user import User


def create_admin() -> None:
    email = os.environ.get("ADMIN_EMAIL")
    password = os.environ.get("ADMIN_PASSWORD")
    if not email or not password:
        raise SystemExit("Set ADMIN_EMAIL and ADMIN_PASSWORD before creating an admin.")
    if len(password) < 12:
        raise SystemExit("ADMIN_PASSWORD must contain at least 12 characters.")
    with SessionLocal() as db:
        existing = db.scalar(select(User).where(func.lower(User.email) == email.lower()))
        if existing:
            existing.role = "admin"
            existing.password_hash = hash_password(password)
        else:
            db.add(User(email=email.strip().lower(), password_hash=hash_password(password), role="admin"))
        db.commit()
    print(f"Administrator account provisioned for {email.strip().lower()}")


if __name__ == "__main__":
    create_admin()
